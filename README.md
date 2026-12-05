# Machine Monitoring CLI

## 1. Project Overview

The Machine Monitoring CLI is a Python-based application developed to manage machine production data, downtime records, and Overall Equipment Effectiveness (OEE).

The application reads machine, production, and downtime information from JSON files and displays the results through a command-line interface.

## 2. Project Objectives

- View machine information.
- View production records.
- View machine downtime records.
- Calculate OEE for each machine.
- Generate machine-wise performance reports.

## 3. Technologies Used

- Python
- JSON
- Object-Oriented Programming (OOP)
- Dataclasses
- Pytest

## 4. Project Structure

```text
oee/
│
├── data/
│   ├── machines.json
│   ├── production.json
│   └── downtime.json
│
├── domain/
│   ├── models.py
│   └── oee.py
│
├── ingest/
│   └── data_loader.py
│
├── tests/
│   ├── test_models.py
│   └── test_oee.py
│
├── cli.py
├── utils.py
└── README.md
```

## 5. CLI Features

The application provides the following menu options:

| Option | Feature | Description |
|---|---|---|
| 1 | View Machines | Displays all machine details. |
| 2 | View Production Records | Displays production counts and shift information. |
| 3 | View Downtime Records | Displays downtime duration and stop reasons. |
| 4 | Calculate OEE | Calculates Availability, Performance, Quality, and OEE. |
| 5 | View Machine Report | Displays machine-wise production, downtime, and OEE details. |
| 6 | Exit | Closes the application. |

## 6. OEE Calculation

Overall Equipment Effectiveness (OEE) is calculated using three components:

**Availability**

```text
Run Time = Planned Production Time - Downtime

Availability = Run Time / Planned Production Time
```

**Performance**

```text
Performance = (Ideal Cycle Time × Total Count) / Run Time
```

Ideal cycle time is converted from seconds to minutes during calculation.

**Quality**

```text
Quality = Good Count / Total Count
```

**Overall Equipment Effectiveness**

```text
OEE = Availability × Performance × Quality
```

## 7. Data Storage

The application uses JSON files to store sample data.

- `machines.json` – Machine details and current status.
- `production.json` – Production counts, shift details, and ideal cycle time.
- `downtime.json` – Downtime duration, reason, and stop classification.

The application reads these files using the data loader module.

## 8. How to Run the Application

### Prerequisites

- Python 3.11 or above

### Run from the project root directory

```bash
python -m oee.cli
```

The command-line menu will appear.

## 9. Running Tests

The project uses pytest for testing.

Install pytest if it is not already installed:

```bash
python -m pip install pytest
```

Run all tests:

```bash
python -m pytest -v
```

## 10. Project Scope

This version focuses on a simple command-line application using predefined JSON data.

It does not include a frontend, backend API, database, live machine connectivity, or automatic data collection.

The application provides the foundation for future machine monitoring and OEE improvements.