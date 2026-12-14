import sqlite3
from contextlib import closing
from fastapi.testclient import TestClient
from backend.app import db, main, shared
from core.storage.store import LearningStore

def test_backup_restore_api(tmp_path, monkeypatch):
    path = tmp_path / "active.sqlite3"
    monkeypatch.setattr(db, "DB_PATH", path)
    monkeypatch.setattr(shared, "store", LearningStore(path))
    monkeypatch.setattr(main, "store", shared.store)
    with TestClient(main.app) as client:
        base = "/api/v2"
        assert client.post(base+"/concepts", json={"concept_id":"ospf","name":"OSPF","type":"ccna","category":"routing"}).status_code == 200
        response = client.get(base+"/backup")
        assert response.status_code == 200
        assert response.content.startswith(b"SQLite format 3\\x00".replace(b"\\x00", bytes([0])))
        headers = {"content-type":"application/vnd.sqlite3","origin":"http://127.0.0.1:8000"}
        assert client.post(base+"/restore/stage",content=response.content,headers={**headers,"origin":"https://example.com"}).status_code == 403
        assert client.post(base+"/restore/stage",content=b"invalid",headers=headers).status_code == 422
        assert client.post(base+"/concepts",json={"concept_id":"bgp","name":"BGP","type":"ccna","category":"routing"}).status_code == 200
        result=client.post(base+"/restore/stage",content=response.content,headers=headers)
        assert result.status_code == 200, result.text
        assert result.json()["active_database_changed"] is False
        restored=LearningStore(tmp_path/result.json()["filename"])
        assert [c.concept_id for c in restored.concepts()]==["ospf"]
        assert len(shared.store.concepts())==2
