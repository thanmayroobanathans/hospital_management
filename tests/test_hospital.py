"""Regression tests: module import, CLI startup and password handling.

Run from the repository root:  python -m pytest tests
Every test runs in a temporary directory, so the real CSV files are never touched.
"""
import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import hospital_management as hm  # noqa: E402  (the import itself is the regression test)

TEST_PASSWORD = 'test-only-password'


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv(hm.PASSWORD_ENV, raising=False)


def test_no_hardcoded_password_in_source():
    for name in ('hospital_management.py', 'streamlit_app.py'):
        src = (ROOT / name).read_text()
        assert '12345' not in src
        assert 'PASSWORD =' not in src


@pytest.mark.parametrize('env, typed, ok', [
    (None, 'anything', False),          # not configured: fail closed
    ('', '', False),                    # empty is not a password
    (TEST_PASSWORD, 'wrong', False),
    (TEST_PASSWORD, '', False),
    (TEST_PASSWORD, TEST_PASSWORD, True),
    (TEST_PASSWORD, f'  {TEST_PASSWORD} ', True),  # surrounding spaces ignored, as before
    (TEST_PASSWORD, None, False),
])
def test_check_password(monkeypatch, env, typed, ok):
    if env is not None:
        monkeypatch.setenv(hm.PASSWORD_ENV, env)
    assert hm.check_password(typed) is ok


def test_authorization_denies_without_env_and_never_prompts(monkeypatch, capsys):
    monkeypatch.setattr(hm.getpass, 'getpass', lambda *_: pytest.fail('should not prompt'))
    assert hm.authorization() is False
    assert hm.PASSWORD_ENV in capsys.readouterr().out


@pytest.mark.parametrize('typed, ok', [('wrong', False), (TEST_PASSWORD, True)])
def test_authorization_with_env(monkeypatch, capsys, typed, ok):
    monkeypatch.setenv(hm.PASSWORD_ENV, TEST_PASSWORD)
    monkeypatch.setattr(hm.getpass, 'getpass', lambda *_: typed)
    assert hm.authorization() is ok
    assert TEST_PASSWORD not in capsys.readouterr().out  # never echoed


def _run_cli(tmp_path, stdin, env_password=None):
    env = {k: v for k, v in os.environ.items() if k != hm.PASSWORD_ENV}
    if env_password is not None:
        env[hm.PASSWORD_ENV] = env_password
    return subprocess.run([sys.executable, str(ROOT / 'hospital_management.py')],
                          input=stdin, capture_output=True, text=True,
                          cwd=tmp_path, env=env, timeout=30)


def test_cli_starts_and_exits(tmp_path):
    r = _run_cli(tmp_path, '5\n')
    assert r.returncode == 0, r.stderr
    assert 'WELCOME TO HOSPITAL MANAGEMENT' in r.stdout
    assert (tmp_path / 'patients.csv').exists()


def test_cli_denies_menu_without_env(tmp_path):
    r = _run_cli(tmp_path, '1\n5\n')
    assert r.returncode == 0, r.stderr
    assert 'Access denied' in r.stdout
    assert 'Welcome to the patient management' not in r.stdout


def test_cli_grants_with_correct_password(tmp_path):
    # No TTY here, so getpass falls back to reading stdin.
    r = _run_cli(tmp_path, f'1\n{TEST_PASSWORD}\n4\n5\n', TEST_PASSWORD)
    assert r.returncode == 0, r.stderr
    assert 'Access Granted.' in r.stdout
    assert 'Welcome to the patient management' in r.stdout
    assert TEST_PASSWORD not in r.stdout


# ---------- Streamlit (skipped if streamlit is not installed) ----------
def _app():
    testing = pytest.importorskip('streamlit.testing.v1')
    return testing.AppTest.from_file(str(ROOT / 'streamlit_app.py'), default_timeout=30)


def test_streamlit_starts_and_login_disabled_without_env():
    at = _app().run()
    assert not at.exception
    assert any(hm.PASSWORD_ENV in e.value for e in at.error)
    assert not at.text_input  # no password box when nothing is configured


def test_streamlit_rejects_wrong_password(monkeypatch):
    monkeypatch.setenv(hm.PASSWORD_ENV, TEST_PASSWORD)
    at = _app().run()
    at.text_input[0].input('wrong').run()
    at.button[0].click().run()
    assert not at.exception
    assert [e.value for e in at.error] == ['Invalid password.']
    assert not at.tabs


def test_streamlit_unlocks_with_correct_password(monkeypatch):
    monkeypatch.setenv(hm.PASSWORD_ENV, TEST_PASSWORD)
    at = _app().run()
    at.text_input[0].input(TEST_PASSWORD).run()
    at.button[0].click().run()
    assert not at.exception
    assert [t.label for t in at.tabs] == ['Patients', 'Doctors', 'Pharmacy', 'Reports']
    assert not any('12345' in c.value for c in at.caption)
