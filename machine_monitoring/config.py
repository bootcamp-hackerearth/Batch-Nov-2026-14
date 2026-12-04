
# Machine data collection configuration

# Sampling interval in seconds
SAMPLE_INTERVAL_SECONDS = 1

# Fixed seed for reproducible simulation
SIMULATION_SEED = 42

# Supported machine operating states
MACHINE_STATES = (
    "RUN",
    "STOP",
    "PLANNED_STOP",
    "OFF",
    "UNKNOWN"
)

# Initial machine configurations
MACHINE_CONFIGS = (
    {
        "machine_id": "M-001",
        "line_id": "L-01",
        "ideal_cycle_s": 60.0
    },
    {
        "machine_id": "M-002",
        "line_id": "L-01",
        "ideal_cycle_s": 60.0
    },
    {
        "machine_id": "M-003",
        "line_id": "L-02",
        "ideal_cycle_s": 60.0
    }
)

# Stop classification configuration
MINOR_STOP_SECONDS = 300
CLASSIFY_DEADLINE_MINUTES = 15

# Data gap alert configuration
GAP_ALERT_MINUTES = 10

# Shift timings
SHIFT_A_START = "06:00"
SHIFT_B_START = "14:00"
SHIFT_C_START = "22:00"

# Plant timezone
TIMEZONE = "Asia/Kolkata"

# Stop classification categories
STOP_CATEGORIES = (
    "Equipment",
    "Material",
    "Changeover",
    "Operator",
    "Quality",
    "Other"
)
