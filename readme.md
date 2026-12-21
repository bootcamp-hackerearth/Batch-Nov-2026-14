# Machine Monitoring System

**UST Global – Batch-Nov-2026-14**

## Project Overview

The Machine Monitoring System is a Flask-based backend application designed to monitor manufacturing machines and analyze their production performance.

The system collects machine readings, detects machine stops and data gaps, calculates production quality, and generates Overall Equipment Effectiveness (OEE) reports.

It provides REST APIs that can be integrated with a frontend application.

## Features

- **Machine Management:** Retrieve registered machine details.
- **Machine Data Ingestion:** Receive machine state and production count readings.
- **Machine Simulation:** Generate simulated machine readings for testing.
- **Stop Detection:** Identify machine stops and calculate stop durations.
- **Stop Classification:** Classify detected stops using stop IDs, categories, and reason codes.
- **Data Gap Detection:** Identify missing machine readings.
- **OEE Calculation:** Calculate Availability, Performance, Quality, and overall OEE.
- **REST APIs:** Provide endpoints for frontend integration.

## Technologies Used

- Python
- Flask
- Flask-SQLAlchemy  
- MySQL
- PyMySQL
- Flask-Cors
- Python Requests
- Postman

## Project Structure

```text
Server/
│
├── api/
│   ├── models/
│   ├── routes/
│   ├── services/
│   ├── extensions.py
│   ├── responses.py
│   ├── errors.py
│   └── __init__.py
│
├── simulate
├── app.py
├── config.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
DATABASE_URL=mysql+pymysql://root:your_password@localhost/machine_monitoring
```

Replace `your_password` with your MySQL password.

### 4. Database Setup

Create the MySQL database:

```sql
CREATE DATABASE machine_monitoring;
```

### 5. Start the Flask Application

Run the Flask application using your configured application entry point.

For example:

```bash
python app.py
```

The backend will be available at:

```text
http://127.0.0.1:5000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/machines` | Retrieve all machines |
| POST | `/api/v1/ingest/states` | Ingest machine readings |
| POST | `/api/v1/stops/detect` | Detect machine stops |
| GET | `/api/v1/stops/` | Retrieve stop events |
| POST | `/api/v1/stops/<stop_id>/classify` | Classify a stop |
| POST | `/api/v1/data-gaps/detect` | Detect data gaps |
| GET | `/api/v1/data-gaps/` | Retrieve data gaps |
| POST | `/api/v1/oee/calculate` | Calculate OEE |
| GET | `/api/v1/oee/` | Retrieve overall OEE |
| GET | `/api/v1/oee/<machine_id>` | Retrieve OEE by machine |

## OEE Metrics

The system calculates four important manufacturing performance metrics:

- **Availability:** Measures the percentage of planned production time during which the machine is running.
- **Performance:** Measures production speed against the ideal cycle time.
- **Quality:** Measures the percentage of good parts produced.
- **OEE:** Represents overall equipment effectiveness.

Formula:

```text
Availability = Run Time / Planned Production Time

Performance = (Ideal Cycle Time × Total Count) / Run Time

Quality = Good Count / Total Count

OEE = Availability × Performance × Quality
```

The calculated values are stored as percentages.

## API Testing

Postman is used to test the REST APIs.

Testing includes:

- Retrieving machine details.
- Sending machine readings.
- Starting machine simulation.
- Detecting and classifying stops.
- Detecting data gaps.
- Calculating and retrieving OEE reports.

