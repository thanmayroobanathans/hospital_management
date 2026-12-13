# City Hospital Management

A hospital management system for patients, doctors, pharmacy stock and sales, with reports. It comes in two interfaces sharing the same CSV data files: a password-protected command-line program and a Streamlit web app.

> This is a school project. It stores data in plain CSV files and uses a fixed password; it is not suitable for real patient data.

## Requirements

- Python 3
- `prettytable` (command-line tables) and `streamlit` (web app)

```sh
pip install -r requirements.txt
```

A `.devcontainer/` configuration is included for GitHub Codespaces or VS Code Dev Containers.

## Getting started

**Command line:**

```sh
python3 hospital_management-1.py
```

The default password is `12345`, set by `PASSWORD` at the top of the file.

**Web app:**

```sh
streamlit run streamlit_app.py
```

See *Known issues* before running the web app.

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

## Known issues

- **The Streamlit app does not start.** `streamlit_app.py` runs `import hospital_management as hm`, but the module file is named `hospital_management-1.py`, and Python cannot import a name containing a hyphen (`ModuleNotFoundError: No module named 'hospital_management'`). Renaming the file to `hospital_management.py` would fix the import.
- The password is hard-coded in the source; a real deployment would read a hashed secret from the environment.
