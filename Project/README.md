# MFG-CP-02: Machine Data Collection and OEE Monitoring

## Problem

Machine stops and output counts are estimated from operator reports, so OEE is
calculated from guesswork. The application collects machine state and part
counts from a simulator, detects production losses, and reports shift OEE.

## Sprint 1 project stage

The project is a Python command-line application. Its current Sprint 1 scope
includes simulated machine readings, machine/stop management, shift OEE,
counter-reset events, data-gap reporting, stop classification, and an OEE plus
stop-time dashboard. Data is stored locally as JSON; no Flask UI or database is
part of the Sprint 1 deliverable.

Sprint 1 completion still depends on trainee-owned learning notes, guided-lab
and GitHub board evidence, and the final acceptance-test/review checklist.
The deployment timezone is configurable through `TIMEZONE` (defaults to UTC);
confirm it against TDD section 19 before using production plant data.

## Run

From the repository root:

```powershell
python -m src.main
```

The menu can register/list machines, start and stop them, collect
simulated readings, save JSON data, calculate shift OEE, list and classify
major stops, show data gaps, and display a dashboard with a seven-day stop
Pareto.

## Configuration

Settings can be provided through environment variables:

- `DATABASE_URL` (reserved for a later database sprint; Sprint 1 uses JSON)
- `MINOR_STOP_SECONDS` (default `300`)
- `CLASSIFY_DEADLINE_MINUTES` (default `15`)
- `GAP_ALERT_MINUTES` (default `10`; gaps longer than this are reported as unknown)
- `MAX_SAMPLE_SLIP_SECONDS` (default `2`)
- `SHIFT_A_START`, `SHIFT_B_START`, `SHIFT_C_START` (defaults `06:00`, `14:00`, `22:00`)
- `TIMEZONE` (default `UTC`; use an IANA timezone when configuring a plant)

Copy `.env.example` to `.env` to configure the application locally. The `.env`
file is ignored by Git. Install the project dependencies with
`python -m pip install -r requirements.txt`.

## Test

```powershell
python -m pytest -q
```
