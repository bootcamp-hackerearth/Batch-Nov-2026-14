from datetime import datetime, timezone

from sqlalchemy import inspect

from app import create_app
from simulator.scenarios import build_records
from extensions import db

T0 = datetime(2026, 12, 10, 0, 30, tzinfo=timezone.utc)


def test_app_startup_leaves_schema_to_migrations():
    app = create_app("sqlite://")
    with app.app_context():
        assert inspect(db.engine).get_table_names() == []


def payload(records):
    return [{"machine_id": r.machine_id, "ts": r.ts.isoformat().replace("+00:00", "Z"),
             "state": r.state.value, "total_count": r.total_count} for r in records]


def test_health(client):
    assert client.get("/health").json == {"status": "ok"}


def test_machine_crud(client):
    payload = {
        "machine_id": "M4",
        "line_id": "L2",
        "ideal_cycle_s": 42.5,
        "opc_endpoint": "opc.tcp://localhost:4840",
    }
    created = client.post("/api/v1/machines", json=payload)
    assert created.status_code == 201
    assert created.json["ideal_cycle_s"] == 42.5
    assert client.get("/api/v1/machines/M4").json == created.json
    assert {row["machine_id"] for row in client.get("/api/v1/machines").json} == {
        "M1", "M2", "M3", "T01", "M4"
    }

    updated = client.put("/api/v1/machines/M4", json={
        "line_id": "L3",
        "ideal_cycle_s": 50,
        "opc_endpoint": None,
    })
    assert updated.status_code == 200
    assert updated.json["line_id"] == "L3"
    assert updated.json["opc_endpoint"] is None
    assert client.delete("/api/v1/machines/M4").status_code == 204
    assert client.get("/api/v1/machines/M4").status_code == 404


def test_machine_crud_rejects_duplicate_and_invalid_values(client):
    duplicate = client.post("/api/v1/machines", json={
        "machine_id": "M1", "line_id": "L1", "ideal_cycle_s": 60,
    })
    assert duplicate.status_code == 409
    invalid = client.post("/api/v1/machines", json={
        "machine_id": "M4", "line_id": "L1", "ideal_cycle_s": 0,
    })
    assert invalid.status_code == 400


def test_machine_delete_conflicts_with_existing_readings(client):
    client.post("/api/v1/ingest/states", json=payload(
        build_records("M1", T0, [("RUN", 1)])
    ))
    response = client.delete("/api/v1/machines/M1")
    assert response.status_code == 409
    assert response.json["code"] == "machine_in_use"


def test_raw_state_retrieval_and_join_query(client):
    client.post("/api/v1/ingest/states", json=payload(
        build_records("M1", T0, [("RUN", 60)])
    ))
    url = "/api/v1/states?machine_id=M1&from=2026-12-10T00:30:10Z&to=2026-12-10T00:30:20Z"
    states = client.get(url)
    assert states.status_code == 200
    assert len(states.json) == 11
    assert states.json[0]["ts"] == "2026-12-10T00:30:10Z"

    joined = client.get(
        "/api/v1/machines/M1/states"
        "?from=2026-12-10T00:30:10Z&to=2026-12-10T00:30:10Z"
    )
    assert joined.status_code == 200
    assert joined.json[0]["machine"]["line_id"] == "L1"
    assert joined.json[0]["state"]["ts"] == "2026-12-10T00:30:10Z"

    assert client.get("/api/v1/states?machine_id=M1").status_code == 400
    assert client.get(
        "/api/v1/states?machine_id=M1&from=2026-12-10T00:31:00Z"
        "&to=2026-12-10T00:30:00Z"
    ).status_code == 400
    assert client.get(
        "/api/v1/states?machine_id=NOPE&from=2026-12-10T00:30:00Z"
        "&to=2026-12-10T00:31:00Z"
    ).status_code == 404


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


def test_invalid_query_and_simulator_values(client):
    assert client.get(
        "/api/v1/oee?machine_id=M1&from=2026-12-11&to=2026-12-10"
    ).status_code == 400
    assert client.get(
        "/api/v1/dashboard/pareto?days=0"
    ).status_code == 400
    assert client.post(
        "/api/v1/simulator/run", json={"hours": -1}
    ).status_code == 400
    assert client.post(
        "/api/v1/simulator/run",
        json={"blackout": {"machine_id": "M1", "minutes": -10}},
    ).status_code == 400
    assert client.post(
        "/api/v1/simulator/run", json={"allow_gaps": "false"}
    ).status_code == 400
    assert client.post(
        "/api/v1/oee/calculate",
        json={"machine_id": "M1", "date": "2026-12-10", "partial": "false"},
    ).status_code == 400


def test_classification_rejects_blank_fields(client):
    client.post("/api/v1/ingest/states",
                json=payload(build_records("M1", T0, [("RUN", 60), ("STOP", 360), ("RUN", 60)])))
    stop = client.get("/api/v1/stops?machine_id=M1").json[0]
    response = client.post(
        f"/api/v1/stops/{stop['stop_id']}/classify",
        json={"category": "equipment", "reason_code": " ", "operator_id": "op1"},
    )
    assert response.status_code == 400


def test_simulator_endpoint_and_summary(client):
    r = client.post("/api/v1/simulator/run", json={"hours": 0.25, "allow_gaps": False})
    assert r.status_code == 201 and r.json["accepted"] == 3 * 900
    s = client.get("/api/v1/states/summary?machine_id=M1").json[0]
    assert s["rows"] == 900