
# Machine data collection configuration

# Sampling interval in seconds
SAMPLE_INTERVAL_SECONDS = 1

# Supported machine operating states
MACHINE_STATES = (
    "RUN",
    "STOP",
    "PLANNED_STOP",
    "OFF",
    "UNKNOWN"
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
