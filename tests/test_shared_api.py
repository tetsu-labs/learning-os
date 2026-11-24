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
