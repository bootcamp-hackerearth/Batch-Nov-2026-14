from datetime import datetime, timezone

from app.infrastructure.simulator.scenarios import build_records

T0 = datetime(2026, 12, 10, 0, 30, tzinfo=timezone.utc)


def payload(records):
    return [{"machine_id": r.machine_id, "ts": r.ts.isoformat().replace("+00:00", "Z"),
             "state": r.state.value, "total_count": r.total_count} for r in records]


def test_health(client):
    assert client.get("/health").json == {"status": "ok"}


def test_ingest_unknown_machine_is_422(client):
    r = client.post("/api/v1/ingest/states", json=[
        {"machine_id": "M99", "ts": "2026-12-10T00:30:00Z", "state": "RUN", "total_count": 0}])
    assert r.status_code == 422


def test_minor_stop_cannot_be_classified(client):
    r = client.post("/api/v1/ingest/states",
                    json=payload(build_records("M1", T0, [("RUN", 60), ("STOP", 120), ("RUN", 60)])))
    assert r.status_code == 202 and r.json["accepted"] == 240
    stops = client.get("/api/v1/stops?machine_id=M1").json
    assert len(stops) == 1 and stops[0]["is_minor"] is True
    r = client.post(f"/api/v1/stops/{stops[0]['stop_id']}/classify",
                    json={"category": "equipment", "reason_code": "R1", "operator_id": "op1"})
    assert r.status_code == 409


def test_classification_flow(client):
    client.post("/api/v1/ingest/states",
                json=payload(build_records("M1", T0, [("RUN", 60), ("STOP", 360), ("RUN", 60)])))
    url = "/api/v1/stops?machine_id=M1&unclassified=true&as_of=2026-12-10T00:53:00Z"
    stops = client.get(url).json
    assert len(stops) == 1                                         # T-04
    sid = stops[0]["stop_id"]
    bad = client.post(f"/api/v1/stops/{sid}/classify",
                      json={"category": "abc", "reason_code": "R1", "operator_id": "op1"})
    assert bad.status_code == 422
    ok = client.post(f"/api/v1/stops/{sid}/classify",
                     json={"category": "equipment", "reason_code": "R1", "operator_id": "op1"})
    assert ok.status_code == 200
    assert client.get(url).json == []
    pareto = client.get("/api/v1/dashboard/pareto?days=7&as_of=2026-12-10T01:00:00Z").json
    assert pareto == [{"category": "equipment", "minutes": 6.0, "share": 1.0}]


def test_oee_endpoints(client):
    client.post("/api/v1/ingest/states", json=payload(build_records("M1", T0, [("RUN", 120)])))
    r = client.post("/api/v1/oee/calculate",
                    json={"machine_id": "M1", "date": "2026-12-10", "shift": "A"})
    assert r.status_code == 200 and r.json[0]["availability"] == 1.0
    rows = client.get("/api/v1/oee?machine_id=M1&from=2026-12-10&to=2026-12-10").json
    assert len(rows) == 1
    assert client.get("/api/v1/oee?machine_id=NOPE").status_code == 404


def test_simulator_endpoint_and_summary(client):
    r = client.post("/api/v1/simulator/run", json={"hours": 0.25, "allow_gaps": False})
    assert r.status_code == 201 and r.json["accepted"] == 3 * 900
    s = client.get("/api/v1/states/summary?machine_id=M1").json[0]
    assert s["rows"] == 900