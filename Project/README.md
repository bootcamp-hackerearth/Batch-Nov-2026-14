# Batch-Nov-2026-14

# Machine Monitoring System -- OEE Calculator

## 1. Project Overview

The Machine Monitoring System is a Python-based command-line application
developed to collect and process machine production data and calculate
Overall Equipment Effectiveness (OEE).

The application supports machine registration, simulated machine data
collection, production counting, stop detection and classification,
data-gap detection, shift-based OEE calculation, and a dashboard showing
OEE metrics and stop analysis.

Machine readings include the machine ID, timestamp, machine state,
cumulative part count, and good part count. The system processes these
readings to generate machine and shift-level reports.

## 2. Features

-   **Machine Management:** Register machines and maintain machine
    details such as machine ID, machine name, production line, and ideal
    cycle time.
-   **Machine Data Collection:** Collect simulated machine-state and
    production-counter readings at regular intervals.
-   **Stop Detection:** Identify machine stops and calculate their
    duration.
-   **Stop Classification:** Classify stops as minor or major based on
    the configured stop threshold.
-   **Stop Categorisation:** Support classification of major stops using
    categories and reason codes.
-   **Production Calculation:** Calculate total and good production
    using cumulative counters and handle counter resets without
    producing negative counts.
-   **Data Gap Detection:** Identify missing machine readings, mark the
    affected time as unknown, and flag long data gaps for alerts.
-   **Shift Management:** Identify shifts using the configured shift
    start times.
-   **OEE Calculation:** Calculate Availability, Performance, Quality,
    and Overall Equipment Effectiveness for a machine and shift.
-   **Completed-Shift Validation:** Validate that a shift has ended and
    that readings cover the shift boundaries before producing a
    completed-shift OEE report.
-   **Dashboard:** Display OEE metrics and seven-day stop Pareto
    information.
-   **CLI Interface:** Provide a menu-driven interface to access the
    application's features.

## 3. Project Structure

The project is organised into configuration, models, services, and
application entry-point modules.

``` text
project/
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── machine.py
│   │   ├── machine_event.py
│   │   └── machine_reading.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── simulator_service.py
│   │   └── oee_service.py
│   │
│   └── utils/
│       └── exceptions.py
│
├── data/
├── tests/
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: Add any additional service, repository, or test modules present
in your local project to this structure.*

## 4. Technologies Used

-   **Python 3** -- Application development and OEE calculations.
-   **CSV / Data Storage** -- Machine reading storage, where configured.
-   **python-dotenv** -- Loading application configuration from
    environment variables.
-   **pytest** -- Automated testing, where test cases are available.
-   **Git and GitHub** -- Version control and collaboration.

## 5. How to Run the Program

**Step 1: Clone the repository**

``` bash
git clone <repository-url>
cd project
```

**Step 2: Create and activate a virtual environment**

Windows PowerShell:

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Step 3: Install dependencies**

``` bash
pip install -r requirements.txt
```

**Step 4: Configure environment variables**

Create a `.env` file in the project root. Configure the values required
by your project.

Example:

``` env
TIMEZONE=Asia/Kolkata
MINOR_STOP_SECONDS=300
GAP_ALERT_MINUTES=10
DATA_GAP_THRESHOLD_SECONDS=60
MAX_SAMPLE_SLIP_SECONDS=2
SHIFT_A_START=06:00
SHIFT_B_START=14:00
SHIFT_C_START=22:00
```

The timezone and shift start times should match the plant's operating
schedule. Do not commit secrets or environment-specific credentials to
GitHub.

**Step 5: Run the application**

Run the application from the project root:

``` bash
python -m src.main
```

**Step 6: Select an option from the CLI menu**

The menu provides options for the available machine-monitoring
operations, including:

-   Machine data collection
-   Machine status and stop operations
-   Stop listing and major-stop classification
-   Data-gap listing
-   Shift OEE calculation
-   Seven-day OEE and stop Pareto dashboard
-   Machine registration
-   Exit

Enter the corresponding option number displayed by the application.

## 6. Running Tests

If the project contains automated tests, run the complete test suite
from the project root:

``` bash
python -m pytest
```

Run a specific test file:

``` bash
python -m pytest tests/test_oee_service.py -v
```

Update the test-file path to match the files available in your project.

## 7. Machine Data and Collection

The simulator generates machine readings at regular intervals. A reading
contains information such as:

-   `machine_id` -- Unique machine identifier.
-   `timestamp` -- Time at which the reading was collected.
-   `state` -- Machine state, such as `RUN`, `STOP`, `PLANNED_STOP`, or
    `OFF`.
-   `part_count` -- Cumulative number of produced parts.
-   `good_count` -- Cumulative number of accepted parts.

Example representation:

``` text
Machine ID: M001
State: RUN
Part Count: 25
Good Count: 23
Timestamp: 2026-12-04T06:00:00+05:30
```

The actual storage format and field names depend on the project's
reading model and data-storage implementation.

## 8. Stop and Data-Gap Rules

-   A machine stop begins when the machine changes from `RUN` to `STOP`.
-   Stops shorter than the configured threshold are treated as minor
    stops.
-   Stops equal to or longer than the configured threshold are treated
    as major stops.
-   Planned stops are handled separately from unplanned stops.
-   A data gap is identified when the time between consecutive readings
    reaches the configured data-gap threshold.
-   Data-gap time is treated as unknown, not as machine running time or
    machine downtime.
-   Long data gaps are flagged according to the configured alert
    threshold.

Default thresholds in the example configuration:

  Setting                      Example value
  -------------------------- ---------------
  Minor-stop threshold           300 seconds
  Data-gap threshold              60 seconds
  Long-gap alert threshold        10 minutes
  Maximum sample slip              2 seconds

## 9. Shift Configuration

The application supports three eight-hour shifts:

  Shift   Start   End
  ------- ------- ------------------
  A       06:00   14:00
  B       14:00   22:00
  C       22:00   06:00 (next day)

Shift times are interpreted using the configured plant timezone.

For completed-shift OEE, the shift must have ended and the collected
readings must cover the beginning and end of the shift. Incomplete
coverage should be reported rather than assuming that unobserved time
was productive running time.

## 10. OEE Metrics

Overall Equipment Effectiveness is calculated using three factors:

**Availability**

``` text
Availability = Run Time / Planned Production Time
```

Availability measures the proportion of planned production time during
which the machine was running.

**Performance**

``` text
Performance = (Ideal Cycle Time × Total Count) / Run Time
```

Performance compares actual production with the production expected at
the ideal cycle time.

**Quality**

``` text
Quality = Good Count / Total Count
```

Quality measures the proportion of total production that meets quality
requirements.

**Overall Equipment Effectiveness**

``` text
OEE = Availability × Performance × Quality
```

The three factors are combined to calculate OEE. The application
displays the metrics as percentages.

## 11. Counter Reset Handling

Production counters are cumulative. If a counter decreases between
consecutive valid readings, the system treats the decrease as a counter
reset.

The new counter value is counted as production after the reset, and a
`counter_reset` event is recorded. This prevents negative production
differences.

Counter differences across invalid intervals or detected data gaps
should not be included in production totals.

## 12. Dashboard

The dashboard provides a summary of machine performance, including:

-   OEE and its Availability, Performance, and Quality components.
-   Machine-wise and shift-wise OEE information.
-   Reports covering the latest seven days.
-   Stop-time Pareto analysis by category.

The dashboard helps identify production losses and the major
contributors to machine downtime.

## 13. Configuration

Application thresholds and shift timings are configurable through
environment variables. Refer to `.env.example` for the supported
settings in the repository.

Keep local `.env` files and credentials out of version control. Commit
only a safe example configuration.

## 14. Version Control

Use Git to track project changes and GitHub to collaborate with team
members.

Typical commands:

``` bash
git status
git add .
git commit -m "Implement completed-shift OEE validation"
git push
```

Coordinate changes through the team's agreed branch and pull-request
workflow.
