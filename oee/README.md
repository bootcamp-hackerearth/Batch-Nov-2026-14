# OEE Monitoring Backend

Flask API for machine-state ingestion, stop classification, shift OEE calculations,
and production-data demonstrations.

## Project layout

- `app/__init__.py` creates the Flask application.
- `config.py` contains application and shift settings.
- `routes/` contains the API endpoints.
- `services/` contains operations that connect the API to database and business logic.
- `domain/` contains machine, stop, shift, and OEE rules.
- `simulator/` creates simulated machine readings.
- `models.py` defines database tables; `crud.py` contains database queries and updates.
- `tests/` contains automated tests.
- `scripts/` contains setup, seeding, and data utility commands.
- `migrations/` contains database schema migrations.
- `postman/` contains the API collection and environment files.

## Requirements and installation

- Python 3.10 or newer
- SQLite for a local development database (default), or MySQL 8+

From the project directory in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

## Configuration and database

`DATABASE_URL` is read from `.env`. The default is `sqlite:///oee.db`, which stores
the database under Flask's `instance` directory. To use MySQL instead, set a
SQLAlchemy URL, for example:

```dotenv
DATABASE_URL=mysql+pymysql://oee_user:your_password@localhost:3306/oee
```

Create the `oee` database and user in MySQL before applying migrations. Encode
special characters in the username or password for use in a URL.

Apply the checked-in Alembic migrations before starting the API:

```powershell
flask --app app db upgrade
```

To create a migration after changing models, generate it, review the generated
revision, and then apply it:

```powershell
flask --app app db migrate -m "Describe the schema change"
flask --app app db upgrade
```

The application does not create or alter tables at startup. `python -m
scripts.init_db` applies migrations and seeds the default machines (`M1`, `M2`,
and `M3`). `python -m scripts.check_db` checks connectivity and required tables.

## Run the API

```powershell
python run.py
```

The development server listens on `http://127.0.0.1:5000`. `GET /health` checks
database connectivity.

## API

All API routes are under `/api/v1`.

### Machines

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/machines` | Create a machine; returns `201` |
| `GET` | `/machines` | List machines |
| `GET` | `/machines/{machine_id}` | Get one machine |
| `PUT` | `/machines/{machine_id}` | Replace editable machine fields |
| `DELETE` | `/machines/{machine_id}` | Delete a machine with no related records; returns `204` |
| `GET` | `/machines/{machine_id}/states?from={ISO timestamp}&to={ISO timestamp}` | Readings joined with machine details |

Create and update requests use a JSON object:

```json
{
  "machine_id": "M4",
  "line_id": "L1",
  "ideal_cycle_s": 60,
  "opc_endpoint": null
}
```

For `PUT`, `machine_id` may be omitted or must match the path. `line_id` and
`ideal_cycle_s` are required; `opc_endpoint` may be a string or `null`. Cycle
time must be positive. Deleting a machine referenced by readings or other
records returns `409`.

### Machine state

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/ingest/states` | Ingest a JSON array of state records |
| `GET` | `/states?machine_id=M1&from=2026-12-10T00:30:00Z&to=2026-12-10T01:00:00Z` | Retrieve raw readings in the inclusive time range |
| `GET` | `/states/summary?machine_id=M1` | Get state counts and time span |

Both `from` and `to` are required by the raw-reading endpoint; timestamps accept
ISO 8601 values (including a trailing `Z`). An unknown machine returns `404`.

### Other endpoints

- `POST /oee/calculate` and `GET /oee?machine_id=M1&from=2026-12-10&to=2026-12-10`
- `GET /stops`, `POST /stops/{stop_id}/classify`
- `GET /alerts`, `GET /gaps`, `GET /counter-events`
- `GET /dashboard/pareto`
- `POST /simulator/run`

Errors are returned as JSON with `error` and `code` fields.

## Tests

Install the requirements, then run:

```powershell
pytest
```

The API tests use an in-memory SQLite database and do not require a separate
database server.

## Postman

Import `postman/oee.postman_collection.json` and
`postman/oee.postman_environment.json` into Postman, then select the **OEE local**
environment. The collection includes T-09 machine CRUD and T-10 raw state/JOIN
requests. Run the requests in each folder in order; the CRUD folder cleans up
its test machine before creating it, and the raw-state folder resets data and
seeds readings first. Regenerate the collection after editing
`scripts/make_postman.py` with:

```powershell
python -m scripts.make_postman
```