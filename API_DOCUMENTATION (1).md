# API Documentation

Base URL: `http://127.0.0.1:5000`
Format: JSON. Authentication: none.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/machines` | List machines |
| POST | `/api/v1/ingest/states` | Send readings |
| GET | `/api/v1/oee` | OEE reports |
| GET | `/api/v1/stops` | List stop events |
| GET | `/api/v1/stops/unclassified` | Overdue unclassified stops |
| POST | `/api/v1/stops/{stop_id}/classify` | Classify a stop |

Errors look like `{"error": "message"}`.

## GET /api/v1/machines

**200**

```json
[
  {"machine_id": "M001", "ideal_cycle_s": 60},
  {"machine_id": "M002", "ideal_cycle_s": 30},
  {"machine_id": "M003", "ideal_cycle_s": 45}
]
```

## POST /api/v1/ingest/states

Send one reading object, or an array of them.

| Field | Type | Required | Rules |
|---|---|---|---|
| `machine_id` | string | yes | A configured machine |
| `ts` | string | yes | ISO 8601 local time, e.g. `2026-12-16T09:30:00` |
| `state` | string | yes | `RUN`, `STOP` or `PLANNED_STOP` |
| `total_count` | integer | yes | 0 or more, the machine's running counter |
| `rejected_count` | integer | yes | 0 or more, not above `total_count` |

```bash
curl -X POST http://127.0.0.1:5000/api/v1/ingest/states \
  -H "Content-Type: application/json" \
  -d '{"machine_id":"M001","ts":"2026-12-16T09:30:00","state":"RUN","total_count":100,"rejected_count":0}'
```

**201** (single reading)

```json
{
  "message": "Machine reading processed successfully",
  "counter_result": {
    "production": 1,
    "rejected_production": 0,
    "good_production": 1,
    "total_production": 2,
    "total_rejected": 0,
    "good_count": 2,
    "counter_reset": null
  },
  "shift_result": {
    "machine_id": "M001",
    "shift_date": "2026-12-16",
    "shift": "A",
    "total_count": 2,
    "rejected_count": 0,
    "good_count": 2,
    "planned_stop_minutes": 0,
    "major_stop_minutes": 6.666666666666667,
    "gap_minutes": 0
  },
  "closed_gap": null,
  "major_stop": {
    "stop_id": "83b6bd4e-88a8-4b33-9a1d-cf1d284c5387",
    "machine_id": "M001",
    "start_ts": "2026-12-16T09:31:00",
    "end_ts": "2026-12-16T09:37:40",
    "duration_s": 400,
    "is_minor": false
  },
  "planned_stop": null
}
```

- `counter_result`: the change from this reading, plus running totals for the machine.
- `shift_result`: totals for the current shift.
- `major_stop`: any stop completed by this reading, including minor ones (check `is_minor`).
- `planned_stop`: a planned stop completed by this reading, with `machine_id`, `start_ts`, `end_ts`, `duration_s`.
- `counter_reset`: set when a counter goes down, with `machine_id`, `ts`, `event`, `counter`.
- `closed_gap`: currently always `null` through the API.

The first reading for a new machine only sets the counter baseline, so its production is 0.

| Status | Error |
|---|---|
| 400 | `Each reading must be a JSON object`, `Missing field: <name>` |
| 400 | `Invalid machine_id`, `Invalid machine state`, `Invalid timestamp` |
| 400 | `Invalid total_count`, `Invalid rejected_count`, `Rejected count cannot exceed total count` |
| 400 | `Rejected production cannot exceed new production` |
| 404 | `Machine not found` |
| 500 | `Failed to save or process reading` |

**202** (array). Each reading is processed separately. The status is 202 even if all are rejected.

```json
{
  "accepted": 0,
  "rejected": 1,
  "rejected_readings": [{"index": 0, "error": "Machine not found"}]
}
```

An empty array returns **400** `Reading list cannot be empty`.

## GET /api/v1/oee

| Query | Required | Description |
|---|---|---|
| `machine_id` | no | Filter by machine |
| `from` | no | Start shift date, `YYYY-MM-DD` |
| `to` | no | End shift date, `YYYY-MM-DD` |

`GET /api/v1/oee?machine_id=M001&from=2026-12-01&to=2026-12-16`

**200**

```json
{
  "reports": [
    {
      "machine_id": "M001",
      "shift_date": "2026-12-16",
      "shift": "A",
      "planned_production_time": 480.0,
      "run_time": 473.3333333333333,
      "availability": 98.6,
      "performance": 0.4,
      "quality": 100.0,
      "oee": 0.4
    }
  ]
}
```

Percentages are rounded to one decimal. Shifts with no production are left out. A shift still in progress is calculated against the full 480 minutes, so its performance looks low.

| Status | Error |
|---|---|
| 400 | `From date cannot be after to date` |
| 400 | `Invalid date format. Use YYYY-MM-DD` (also returned if a shift's calculation fails) |
| 404 | `Machine not found` |

## GET /api/v1/stops

| Query | Required | Description |
|---|---|---|
| `machine_id` | no | Filter by machine |
| `unclassified` | no | `true` or `false` (default). `true` follows the rule in the next section |

**200**, newest first:

```json
{
  "stops": [
    {
      "stop_id": "83b6bd4e-88a8-4b33-9a1d-cf1d284c5387",
      "machine_id": "M001",
      "start_ts": "2026-12-16T09:31:00",
      "end_ts": "2026-12-16T09:37:40",
      "duration_s": 400,
      "is_minor": false,
      "category": null,
      "reason_code": null,
      "classified_by": null,
      "classified_at": null
    }
  ]
}
```

Errors: **400** `unclassified must be true or false`, **404** `Machine not found`.

## GET /api/v1/stops/unclassified

Returns major stops that are still unclassified **and** ended more than 15 minutes ago. These can no longer be classified.

**200**: `{"unclassified_stops": [ ...stop objects... ]}`

## POST /api/v1/stops/{stop_id}/classify

| Field | Required | Rules |
|---|---|---|
| `category` | yes | `equipment`, `material`, `changeover`, `operator`, `quality`, `other` |
| `reason_code` | yes | Non-empty string |
| `operator_id` | yes | Non-empty string |

```json
{"category": "equipment", "reason_code": "E1", "operator_id": "OP1"}
```

**200**: `{"message": "Stop classified successfully", "stop": { ...stop object... }}`

| Status | Error |
|---|---|
| 400 | `Invalid JSON data`, `Operator ID is required`, `Reason code is required` |
| 400 | `Stop is already classified`, `Classification deadline has expired` |
| 404 | `Stop event not found` |
| 409 | `Minor stops do not require classification` |
| 422 | `Invalid stop category` |
| 500 | `Failed to classify stop` |
