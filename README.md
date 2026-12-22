# OEE Monitoring API (MFG-CP-02)

A Flask backend that takes machine readings, tracks production and stops per shift, and reports OEE (Overall Equipment Effectiveness).

## Features

- Accepts single or batch machine readings
- Tracks production, rejects and counter resets
- Records unexpected stops and lets an operator classify major ones
- Tracks planned stop time per shift
- Calculates availability, performance, quality and OEE for each shift

## Tech stack

Python 3.11, Flask, Flask-SQLAlchemy, MySQL (PyMySQL), pytest

## Setup

1. Create a MySQL database:

   ```sql
   CREATE DATABASE oee_db;
   ```

2. Create a virtual environment and install dependencies (from the `backend` folder):

   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows
   source .venv/bin/activate       # Linux / macOS
   pip install -r requirements.txt
   ```

3. Create a `.env` file in `backend`:

   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_NAME=oee_db
   DB_USER=your_user
   DB_PASSWORD=your_password
   ```

4. Check the connection, then create the tables and machines:

   ```bash
   python check_db.py
   python init_db.py
   ```

5. Start the API at `http://127.0.0.1:5000`:

   ```bash
   python run.py
   ```

`run.py` starts Flask in debug mode. Use it for local development only.

## Simulator

With the API running, open a second terminal:

```bash
python -m simulator.simulator
```

It sends a batch for all three machines every second. Its stops last only a few seconds, so they count as minor.

`python main.py` is a separate console demo. It processes simulated data in memory, without calling the API or saving to the database.

## Tests

```bash
python -m pytest
```

Some tests need a reachable, initialised database.

## Business rules

| Rule | Value |
|---|---|
| Shift A | 06:00 to 14:00 |
| Shift B | 14:00 to 22:00 |
| Shift C | 22:00 to 06:00 (dated to the day it starts) |
| Shift length | 480 minutes |
| Major stop | 300 seconds or more |
| Classification window | 15 minutes after the stop ends |
| Data gap | Starts after 60 s of silence, alert at 10 min (`main.py` only) |

OEE calculation:

- Planned production time = 480 - planned stop minutes - gap minutes
- Run time = planned production time - major stop minutes
- Availability = run time / planned production time
- Performance = (ideal cycle seconds x total count / 60) / run time
- Quality = good count / total count
- OEE = availability x performance x quality

## Machines

Set in `app/machine_config.py`.

| Machine | Ideal cycle (s) |
|---|---|
| M001 | 60 |
| M002 | 30 |
| M003 | 45 |

## Project structure

```
backend/
├── app/
│   ├── models/        database tables
│   ├── routes/        API endpoints
│   ├── services/      business logic
│   └── machine_config.py
├── simulator/
├── tests/
├── init_db.py
├── check_db.py
├── main.py
└── run.py
```

## Known limitations

- No authentication.
- The API never checks for silent machines, so data gaps are not recorded through it.
- Detector state is held in memory. Open stops are lost on restart, and multiple server processes would not share state.
- Planned stops are added to shift totals but not saved as individual events.

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for the endpoints.
