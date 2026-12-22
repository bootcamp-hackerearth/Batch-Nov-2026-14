"""Generates the Postman collection and environment.
Run: python -m scripts.make_postman   (writes into the postman/ folder)
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUT = Path("postman")
T0 = datetime(2026, 12, 10, 0, 30, tzinfo=timezone.utc)    # 06:00 IST = start of shift A
R = "pm.response.json()"


def at(seconds: int) -> str:
    return (T0 + timedelta(seconds=seconds)).isoformat().replace("+00:00", "Z")


def rec(machine, seconds, state, count, reject=0):
    r = {"machine_id": machine, "ts": at(seconds), "state": state, "total_count": count}
    if reject:
        r["reject_count"] = reject
    return r


def status(code):
    return f'pm.test("status is {code}", () => pm.response.to.have.status({code}));'


def check(title, condition):
    return f'pm.test("{title}", () => pm.expect({condition}).to.be.true);'


def req(name, method, path, body=None, tests=(), compact=False, raw=None):
    request = {"method": method, "header": [], "url": "{{base_url}}" + path}
    if body is not None or raw is not None:
        text = raw if raw is not None else json.dumps(body, indent=None if compact else 2)
        request["header"] = [{"key": "Content-Type", "value": "application/json"}]
        request["body"] = {"mode": "raw", "raw": text,
                           "options": {"raw": {"language": "json"}}}
    item = {"name": name, "request": request}
    if tests:
        item["event"] = [{"listen": "test",
                          "script": {"type": "text/javascript", "exec": list(tests)}}]
    return item


def folder(name, *items):
    return {"name": name, "item": list(items)}


def reset():
    return req("Reset data", "POST", "/api/v1/simulator/reset", tests=[status(200)])


def ingest(name, records, extra=(), compact=False):
    return req(name, "POST", "/api/v1/ingest/states", records,
               tests=[status(202), *extra], compact=compact)


def calc(name, machine, shift, tests):
    return req(name, "POST", "/api/v1/oee/calculate",
               {"machine_id": machine, "date": "2026-12-10", "shift": shift}, tests=tests)


CLASSIFY = {"category": "equipment", "reason_code": "R1", "operator_id": "op1"}

# ---------------------------------------------------------------- data builders
def t01_records():
    """One full shift A, one record per minute: 400 run + 50 stop + 30 planned stop,
    360 parts, 20 rejects."""
    out, run_j, count = [], 0, 0
    for minute in range(480):
        if minute < 60 or 110 <= minute < 240 or minute >= 270:
            state = "RUN"
        elif minute < 110:
            state = "STOP"
        else:
            state = "PLANNED_STOP"
        reject = 0
        if state == "RUN":
            count = 360 * run_j // 399
            reject = 1 if run_j % 20 == 19 else 0
            run_j += 1
        out.append(rec("M1", minute * 60, state, count, reject))
    out.append(rec("M1", 480 * 60 - 1, "RUN", count))          # closes the shift at 14:00 IST
    return out


def t07_records():
    """Stop from 13:50 to 14:10 IST (08:20 to 08:40 UTC), across the A/B boundary."""
    start = 28200
    out = [rec("M1", start - 60, "RUN", 0)]
    for o in sorted(set(range(0, 1200, 60)) | {599}):           # 599 = last second of shift A
        out.append(rec("M1", start + o, "STOP", 0))
    out.append(rec("M1", start + 1200, "RUN", 0))
    return out


# ---------------------------------------------------------------- folders
setup = folder("0 Setup", req("Health", "GET", "/health",
                              tests=[status(200), check("database ok", f'{R}.status === "ok"')]))

t01 = folder(
    "T-01 OEE example (BR-02)", reset(),
    ingest("Ingest one full shift (481 records)", t01_records(),
           [check("481 accepted", f"{R}.accepted === 481"),
            check("no gaps", f"{R}.gaps_created === 0")], compact=True),
    calc("Calculate shift A", "M1", "A", [
        status(200),
        check("planned 450 min", f"{R}[0].planned_min === 450"),
        check("run 400 min", f"{R}[0].run_min === 400"),
        check("availability 0.8889", f"{R}[0].availability === 0.8889"),
        check("performance 0.9", f"{R}[0].performance === 0.9"),
        check("quality 0.9444", f"{R}[0].quality === 0.9444"),
        check("OEE is 75.6 percent", f"{R}[0].oee_pct === 75.6")]),
    req("Read OEE back", "GET", "/api/v1/oee?machine_id=M1&from=2026-12-10&to=2026-12-10",
        tests=[status(200), check("one row", f"{R}.length === 1"),
               check("OEE is 75.6 percent", f"{R}[0].oee_pct === 75.6")]))

t02 = folder(
    "T-02 Minor stop (BR-03)", reset(),
    ingest("Ingest a 120 s stop", [rec("M1", 0, "RUN", 0), rec("M1", 60, "STOP", 0),
                                   rec("M1", 120, "STOP", 0), rec("M1", 180, "RUN", 0),
                                   rec("M1", 240, "RUN", 1)],
           [check("5 accepted", f"{R}.accepted === 5")]),
    req("List stops", "GET", "/api/v1/stops?machine_id=M1", tests=[
        status(200), check("one stop", f"{R}.length === 1"),
        check("duration 120 s", f"{R}[0].duration_s === 120"),
        check("is minor", f"{R}[0].is_minor === true"),
        "pm.collectionVariables.set('stop_id', pm.response.json()[0].stop_id);"]),
    req("Unclassified list stays empty", "GET",
        f"/api/v1/stops?machine_id=M1&unclassified=true&as_of={at(7200)}",
        tests=[status(200), check("empty", f"{R}.length === 0")]),
    req("Classify minor stop -> 409", "POST", "/api/v1/stops/{{stop_id}}/classify", CLASSIFY,
        tests=[status(409), check("code minor_stop", f'{R}.code === "minor_stop"')]),
    calc("No availability loss", "M1", "A", [
        status(200), check("availability 1", f"{R}[0].availability === 1")]))

t03 = folder(
    "T-03 Data gap excluded (BR-01)", reset(),
    ingest("Ingest with a 10 minute silence",
           [rec("M1", 0, "RUN", 0), rec("M1", 60, "RUN", 1),
            rec("M1", 661, "RUN", 11), rec("M1", 720, "RUN", 12)],
           [check("one gap", f"{R}.gaps_created === 1"),
            check("one alert", f"{R}.alerts_raised === 1")]),
    req("Gap row", "GET", "/api/v1/gaps?machine_id=M1", tests=[
        status(200), check("one gap", f"{R}.length === 1"),
        check("600 s long", f"{R}[0].duration_s === 600"),
        check("status unknown", f'{R}[0].status === "unknown"')]),
    req("No stop row", "GET", "/api/v1/stops?machine_id=M1",
        tests=[status(200), check("no stops", f"{R}.length === 0")]),
    req("Gap alert", "GET", "/api/v1/alerts?type=data_gap", tests=[
        status(200), check("one alert", f"{R}.length === 1"),
        check("10 minutes", f"{R}[0].gap_minutes === 10")]),
    calc("Gap removed from planned time", "M1", "A", [
        status(200), check("planned about 2.02 min", f"Math.abs({R}[0].planned_min - 2.02) < 0.05")]))

t04 = folder(
    "T-04 Classification deadline (BR-03)", reset(),
    ingest("Ingest a 6 minute stop",
           [rec("M1", 0, "RUN", 0)] + [rec("M1", s, "STOP", 0) for s in range(60, 420, 60)]
           + [rec("M1", 420, "RUN", 0), rec("M1", 480, "RUN", 1)]),
    req("10 minutes after the stop: not listed yet", "GET",
        f"/api/v1/stops?machine_id=M1&unclassified=true&as_of={at(420 + 600)}",
        tests=[status(200), check("empty", f"{R}.length === 0")]),
    req("16 minutes after the stop: listed", "GET",
        f"/api/v1/stops?machine_id=M1&unclassified=true&as_of={at(420 + 960)}", tests=[
            status(200), check("one stop", f"{R}.length === 1"),
            check("360 s", f"{R}[0].duration_s === 360"),
            "pm.collectionVariables.set('stop_id', pm.response.json()[0].stop_id);"]),
    req("Invalid category -> 422", "POST", "/api/v1/stops/{{stop_id}}/classify",
        {**CLASSIFY, "category": "abc"},
        tests=[status(422), check("code", f'{R}.code === "invalid_category"')]),
    req("Classify -> 200", "POST", "/api/v1/stops/{{stop_id}}/classify", CLASSIFY,
        tests=[status(200), check("classified", f'{R}.status === "classified"')]),
    req("List is empty after classifying", "GET",
        f"/api/v1/stops?machine_id=M1&unclassified=true&as_of={at(420 + 960)}",
        tests=[status(200), check("empty", f"{R}.length === 0")]),
    req("Pareto", "GET", f"/api/v1/dashboard/pareto?days=7&as_of={at(3600)}", tests=[
        status(200), check("one category", f"{R}.length === 1"),
        check("equipment 6 min", f'{R}[0].category === "equipment" && {R}[0].minutes === 6'),
        check("share 1", f"{R}[0].share === 1")]))

t05 = folder(
    "T-05 Counter reset", reset(),
    ingest("Counter goes 89999, 90000, 12",
           [rec("M1", 0, "RUN", 89999), rec("M1", 1, "RUN", 90000), rec("M1", 2, "RUN", 12)],
           [check("one reset", f"{R}.counter_resets === 1")]),
    req("Counter event", "GET", "/api/v1/counter-events?machine_id=M1", tests=[
        status(200), check("one event", f"{R}.length === 1"),
        check("counter_reset", f'{R}[0].event === "counter_reset"')]),
    req("Increment is 12, never negative", "GET", "/api/v1/states/summary?machine_id=M1",
        tests=[status(200), check("parts = 0 + 1 + 12", f"{R}[0].parts === 13")]))

t06 = folder(
    "T-06 Silent controller", reset(),
    ingest("Ingest then go silent", [rec("M1", 0, "RUN", 0), rec("M1", 60, "RUN", 1)]),
    req("Check after 9 minutes", "POST", "/api/v1/alerts/check", {"now": at(60 + 540)},
        tests=[status(200), check("nothing raised", f"{R}.raised === 0")]),
    req("Check after 10 minutes", "POST", "/api/v1/alerts/check", {"now": at(60 + 600)},
        tests=[status(200), check("one raised", f"{R}.raised === 1"),
               check("data_gap", f'{R}.alerts[0].type === "data_gap"')]),
    req("Check again: no duplicate", "POST", "/api/v1/alerts/check", {"now": at(60 + 660)},
        tests=[status(200), check("nothing raised", f"{R}.raised === 0")]),
    req("Alert list", "GET", "/api/v1/alerts?type=data_gap",
        tests=[status(200), check("one alert", f"{R}.length === 1")]))

t07 = folder(
    "T-07 Shift boundary", reset(),
    ingest("Stop from 13:50 to 14:10 plant time", t07_records(),
           [check("23 accepted", f"{R}.accepted === 23")]),
    calc("Shift A loses 10 minutes", "M1", "A", [
        status(200), check("shift A", f'{R}[0].shift === "A"'),
        check("planned about 11 min", f"Math.abs({R}[0].planned_min - 11) < 0.05"),
        check("10 stop minutes", f"Math.abs(({R}[0].planned_min - {R}[0].run_min) - 10) < 0.05")]),
    calc("Shift B loses 10 minutes", "M1", "B", [
        status(200), check("shift B", f'{R}[0].shift === "B"'),
        check("10 stop minutes", f"Math.abs(({R}[0].planned_min - {R}[0].run_min) - 10) < 0.05")]))

t08 = folder(
    "T-08 Simulator (BR-01)", reset(),
    req("Run 3 machines for 1 hour", "POST", "/api/v1/simulator/run",
        {"hours": 1, "seed": 42, "allow_gaps": False}, tests=[
            status(201), check("10800 rows", f"{R}.accepted === 10800"),
            check("no gaps", f"{R}.gaps_created === 0")]),
    req("Rows per machine", "GET", "/api/v1/states/summary", tests=[
        status(200), check("3 machines", f"{R}.length === 3"),
        check("3600 rows each", f"{R}.every(m => m.rows === 3600)"),
        check("parts were counted", f"{R}.every(m => m.parts > 0)")]))

t09 = folder(
    "T-09 Machine CRUD",
    req("Delete test machine if present", "DELETE", "/api/v1/machines/PM-CRUD-01",
        tests=['pm.test("status is 204 or 404", () => '
               'pm.expect([204, 404]).to.include(pm.response.code));']),
    req("Create machine", "POST", "/api/v1/machines",
        {"machine_id": "PM-CRUD-01", "line_id": "L1", "ideal_cycle_s": 60,
         "opc_endpoint": None}, tests=[
            status(201), check("created machine", f'{R}.machine_id === "PM-CRUD-01"')]),
    req("List machines", "GET", "/api/v1/machines", tests=[
        status(200), check("created machine is listed",
                           f'{R}.some(m => m.machine_id === "PM-CRUD-01")')]),
    req("Get machine", "GET", "/api/v1/machines/PM-CRUD-01", tests=[
        status(200), check("machine id", f'{R}.machine_id === "PM-CRUD-01"')]),
    req("Update machine", "PUT", "/api/v1/machines/PM-CRUD-01",
        {"line_id": "L2", "ideal_cycle_s": 45, "opc_endpoint": None}, tests=[
            status(200), check("line updated", f'{R}.line_id === "L2"'),
            check("cycle updated", f"{R}.ideal_cycle_s === 45")]),
    req("Delete machine", "DELETE", "/api/v1/machines/PM-CRUD-01",
        tests=[status(204)]))

t10 = folder(
    "T-10 Raw states and machine-state JOIN", reset(),
    ingest("Seed two machine readings", [
        rec("M1", 0, "RUN", 0),
        rec("M1", 1, "RUN", 1),
    ], [check("two accepted", f"{R}.accepted === 2")]),
    req("Read raw machine states", "GET",
        f"/api/v1/states?machine_id=M1&from={at(0)}&to={at(1)}", tests=[
            status(200), check("two readings", f"{R}.length === 2"),
            check("ordered readings", f"{R}[0].ts < {R}[1].ts")]),
    req("Join machine details with readings", "GET",
        f"/api/v1/machines/M1/states?from={at(0)}&to={at(1)}", tests=[
            status(200), check("two joined readings", f"{R}.length === 2"),
            check("machine details included", f'{R}[0].machine.machine_id === "M1"'),
            check("reading included", f'{R}[0].state.machine_id === "M1"')]))

validation = folder(
    "Validation and errors",
    req("Unknown machine -> 422", "POST", "/api/v1/ingest/states", [rec("M99", 0, "RUN", 0)],
        tests=[status(422), check("code", f'{R}.code === "unknown_machine"')]),
    req("Invalid state is rejected", "POST", "/api/v1/ingest/states", [rec("M1", 0, "BOGUS", 0)],
        tests=[status(202), check("0 accepted", f"{R}.accepted === 0"),
               check("1 rejected", f"{R}.rejected === 1")]),
    req("Body is not an array -> 400", "POST", "/api/v1/ingest/states",
        raw='{"machine_id": "M1"}', tests=[status(400)]),
    req("OEE for unknown machine -> 404", "GET", "/api/v1/oee?machine_id=NOPE",
        tests=[status(404)]),
    req("Classify unknown stop -> 404", "POST", "/api/v1/stops/no-such-stop/classify", CLASSIFY,
        tests=[status(404), check("code", f'{R}.code === "stop_not_found"')]))


def main():
    OUT.mkdir(exist_ok=True)
    collection = {
        "info": {
            "name": "OEE monitoring - backend",
            "description": "MFG-CP-02 acceptance tests T-01 to T-10. Scenario folders initialize "
                           "or clean up their own data, so folders can be run in any order.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
        "variable": [{"key": "stop_id", "value": ""}],
        "item": [setup, t01, t02, t03, t04, t05, t06, t07, t08, t09, t10, validation]}
    environment = {
        "name": "OEE local",
        "values": [{"key": "base_url", "value": "http://localhost:5000",
                    "type": "default", "enabled": True}],
        "_postman_variable_scope": "environment"}
    (OUT / "oee.postman_collection.json").write_text(json.dumps(collection, indent=2))
    (OUT / "oee.postman_environment.json").write_text(json.dumps(environment, indent=2))
    print("written to", OUT.resolve())


if __name__ == "__main__":
    main()