from fastapi.testclient import TestClient
from backend.app import shared, db
from backend.app.main import app
from core.storage.store import LearningStore

def test_http_learning_cycle(tmp_path, monkeypatch):
    path = tmp_path / "api.sqlite"
    monkeypatch.setattr(db, "DB_PATH", path)
    monkeypatch.setattr(shared, "store", LearningStore(path))
    # Startup also references the original store in main; isolate it.
    from backend.app import main
    monkeypatch.setattr(main, "store", shared.store)
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        base = "/api/v2"
        assert client.post(base+"/concepts", json={"concept_id":"ospf","name":"OSPF","type":"ccna","category":"routing","definition":"Link-state","importance":.9}).status_code == 200
        event = {"event_id":"e1","concept_id":"ospf","source":"pingt","event_type":"wrong_answer"}
        for _ in range(2):
            response = client.post(base+"/events", json=event)
            assert response.status_code == 200
            assert response.json()["wrong_count"] == 1
        response = client.post(base+"/events", json={"concept_id":"ospf","source":"web_reader","event_type":"recall_failure"})
        assert response.status_code == 200
        assert response.json()["recall_failure"] == 1
        assert client.get(base+"/concepts").json()[0]["wrong_count"] == 1
        assert client.get(base+"/reviews").json()[0]["concept_id"] == "ospf"
        assert "OSPF" in client.get(base+"/anki").text
        assert client.get(base+"/reviews?limit=31").status_code == 422
        assert client.post(base+"/events", json={**event,"concept_id":"missing"}).status_code == 404
        assert client.get("/dashboard").status_code == 200

def test_pingt_ccna_report_http(tmp_path, monkeypatch):
    path = tmp_path / "progress.sqlite"
    monkeypatch.setattr(db, "DB_PATH", path)
    monkeypatch.setattr(shared, "store", LearningStore(path))
    from backend.app import main
    monkeypatch.setattr(main, "store", shared.store)
    with TestClient(app) as client:
        base = "/api/v2"
        assert client.get(base+"/pingt/ccna").json()["accuracy_pct"] is None
        assert client.post(base+"/concepts", json={"concept_id":"test","name":"OSPF","type":"ccna","category":"routing"}).status_code == 200
        event = {"event_id":"actual-1","concept_id":"test","source":"pingt","event_type":"correct_answer"}
        assert client.post(base+"/events", json=event).status_code == 200
        assert client.post(base+"/events", json=event).status_code == 200
        r = client.get(base+"/pingt/ccna")
        assert r.json()["attempts"] == 1
        assert r.json()["accuracy_pct"] == 100
        assert r.headers["cache-control"] == "no-store"
        csv = client.get(base+"/pingt/ccna/csv")
        assert csv.status_code == 200 and "OSPF" in csv.text
        assert "attachment" in csv.headers["content-disposition"]
