
# Machine Data Collection & OEE Monitoring

## Project Overview 

The **Machine Data Collection & OEE Monitoring** system is a Python Flask-based backend application designed to collect and analyze machine data automatically.

The application receives machine-state and production-count readings through REST APIs, stores the readings in a MySQL database, detects machine stops and missing data intervals, identifies production-counter resets, and calculates Overall Equipment Effectiveness (OEE) for machine shifts.

A Python-based simulator generates sample readings for three machines (`M1`, `M2`, and `M3`) and sends them to the ingestion API. The backend exposes APIs that can be tested using Postman and integrated with a frontend application.

## Features

- **Machine Data Ingestion:** Receive machine ID, timestamp, machine state, and cumulative production count through a REST API.
- **Machine Simulation:** Generate simulated readings for three machines and submit them to the backend.
- **Machine State Validation:** Validate machine registration, state values, timestamps, and production counts before storing readings.
- **Stop Detection:** Identify machine stop intervals from consecutive machine-state readings and store stop events.
- **Stop Classification:** Classify eligible stop events using categories, reason codes, and operator IDs.
- **Data Gap Detection:** Identify intervals where expected machine readings are missing, while checking for overlapping recorded machine stops.
- **OEE Calculation:** Calculate Availability, Performance, Quality, and overall OEE for machine shifts.
- **Dashboard Data:** Provide stop-time summaries by category for Pareto analysis.
- **REST APIs:** Expose endpoints for ingestion, stop management, data gaps, counter events, OEE reports, and dashboard data.



## Project Structure

```text
oee/
│
├── api/
│   └── routes/
│       ├── ingest.py
│       ├── stops.py
│       ├── alerts.py
│       ├── counters.py
│       ├── oee.py
│       └── dashboard.py
│
├── services/
│   ├── ingest_service.py
│   ├── stop_service.py
│   ├── classification_service.py
│   ├── gap_service.py
│   ├── counter_service.py
│   ├── oee_service.py
│   └── dashboard_service.py
│
├── simulator/
│   └── machine_sim.py
│
├── app.py
├── config.py
├── database.py
├── database_models.py
├── requirements.txt
├── .env
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd oee
```

Replace `<repository-url>` with the repository URL.

### 2. Install Dependencies

### 3. Configure Environment Variables

Create a `.env` file in the project root and provide the MySQL password:

```env
DB_PASSWORD=your_mysql_password
```

Replace `your_mysql_password` with your MySQL root password.

The current `config.py` builds the database URL using these settings:

- MySQL username: `root`
- Host: `localhost`
- Port: `3306`
- Database: `machine_oee_monitoring`

The database name and other connection settings are currently defined in `config.py`.

### 4. Create the MySQL Database

Open MySQL Workbench or a MySQL client and execute:

```sql
CREATE DATABASE machine_oee_monitoring;
```

### 5. Create the Database Tables

From the project root, run:

```bash
python database.py
```

The `database.py` module tests the database connection and creates missing tables from the SQLAlchemy models.


### 6. Start the Flask Application

From the project root, run:

```bash
python app.py
```

The backend runs locally at:

```text
http://127.0.0.1:5000
```

Keep the Flask application running while sending requests or running the simulator.



## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/ingest/states` | Validate and ingest machine readings |
| POST | `/api/v1/stops/detect` | Detect and store completed machine stops |
| GET | `/api/v1/stops/` | Retrieve stop records, optionally filtered by machine or classification status |
| POST | `/api/v1/stops/<stop_id>/classify` | Classify an eligible stop |
| POST | `/api/v1/alerts/data-gaps/detect` | Detect and store data gaps |
| GET | `/api/v1/alerts/data-gaps` | Retrieve stored data gaps |
| POST | `/api/v1/oee/calculate` | Calculate and store OEE records |
| GET | `/api/v1/oee/?machine_id=M1&from=YYYY-MM-DD&to=YYYY-MM-DD` | Retrieve OEE records for a machine and date range |
| GET | `/api/v1/dashboard/pareto?machine_id=M1&days=7` | Retrieve stop time grouped by category for Pareto analysis |


## OEE Metrics

The system calculates four key manufacturing performance metrics.

### 1. Availability

Measures the proportion of planned production time during which the machine is running.

```text
Availability = Run Time / Planned Production Time
```

### 2. Performance

Measures production output against the ideal production rate.

```text
Performance = (Ideal Cycle Time × Total Count) / Run Time
```

The implementation converts the time units so that the calculation uses minutes for run time and seconds for ideal cycle time.

### 3. Quality

Measures the proportion of produced parts that meet quality requirements.

```text
Quality = Good Count / Total Count
```

### 4. Overall Equipment Effectiveness (OEE)

Combines the three metrics into one performance measure.

```text
OEE = Availability × Performance × Quality
```

The service stores the calculated metrics as decimal ratios rounded to four decimal places. For example, `0.8500` represents 85% when displayed as a percentage.


## API Testing

Postman can be used to test the REST APIs.

Testing can cover:

- Retrieving and validating registered machine data through the database setup.
- Sending valid and invalid machine readings.
- Running the machine simulator.
- Detecting and retrieving stop events.
- Classifying eligible stops and checking invalid classification requests.
- Detecting and retrieving data gaps.
- Calculating OEE and retrieving shift reports.
- Retrieving stop-time category summaries for Pareto analysis.


