# City Hospital Management

A hospital management system for patients, doctors, pharmacy stock and sales, with reports. It comes in two interfaces sharing the same CSV data files: a password-protected command-line program and a Streamlit web app.

> This is a school project. It stores data in plain CSV files with a single shared password; it is not suitable for real patient data.

## Requirements

- Python 3
- `prettytable` (command-line tables) and `streamlit` (web app)

```sh
pip install -r requirements.txt
```

A `.devcontainer/` configuration is included for GitHub Codespaces or VS Code Dev Containers.

## Getting started

**Password:** both interfaces read the password from the `HOSPITAL_PASSWORD` environment variable. There is no default: if it is unset or empty, every login is refused. Set it in your shell (not in a committed file), for example:

```sh
read -rs HOSPITAL_PASSWORD && export HOSPITAL_PASSWORD
```

In GitHub Codespaces, add it as a Codespaces secret named `HOSPITAL_PASSWORD`.

**Command line:**

```sh
python3 hospital_management.py
```

**Web app:**

```sh
streamlit run streamlit_app.py
```

## Features

- **Patients:** register, list and search patients, with vitals (blood group, weight, height, blood pressure, temperature) and an assigned doctor.
- **Doctors:** add, list, search and delete doctors, with speciality, working hours and room.
- **Pharmacy:** add medicines, list and search stock, adjust stock levels and sell medicines with numbered receipts.
- **Reports:** low-stock medicines, expired and expiring medicines, patients per doctor, patient statistics and a pharmacy sales summary.

## Data files

| File | Contents |
|---|---|
| `patients.csv` | Patient ID, name, age, gender, phone, disease, in-patient flag, admission date and time, vitals, doctor ID |
| `doctor.csv` | Doctor ID, name, gender, speciality, working hours, room |
| `medicine.csv` | Medicine ID, name, use, stock, cost per unit, expiry date, company |
| `sales.csv` | Receipt number, date, medicine ID, name, quantity, subtotal |

The files are created with headers if missing, and ship with sample records.

## Tests

```sh
pip install pytest
python -m pytest tests
```

The tests run in a temporary folder and never touch the CSV files. The Streamlit tests are skipped if `streamlit` is not installed.

## Known limitations

- One shared password for all users, with no lockout after failed attempts.
- `.devcontainer/devcontainer.json` starts Streamlit with CORS and XSRF protection turned off (`--server.enableCORS false --server.enableXsrfProtection false`), so drop those flags outside Codespaces.
