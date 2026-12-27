from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.app import glossary

def test_dictionary_endpoint(monkeypatch):
    app = FastAPI()
    app.include_router(glossary.router)
    client = TestClient(app, base_url="http://127.0.0.1:8000", client=("127.0.0.1", 50000))
    path = "/api/v2/glossary/define"
    headers = {"X-Learning-OS-Glossary": "1", "Origin": "chrome-extension://" + "a"*32}
    data = {"term": "OSPF", "domain": "ccna"}
    monkeypatch.setenv("LEARNING_OS_GLOSSARY_PROVIDER", "api")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert client.post(path, json=data, headers=headers).status_code == 503
    assert client.post(path, json=data).status_code == 403
    assert client.post(path, json=data, headers={**headers,"Origin":"https://evil.example"}).status_code == 403
    assert client.post(path, json={**data,"question":"secret"}, headers=headers).status_code == 422
    assert client.post(path, json={**data,"term":"what?"}, headers=headers).status_code == 422
    monkeypatch.setenv("OPENAI_API_KEY","test-key")
    calls = []
    def fake(term, domain, key):
        calls.append((term,domain,key))
        return "リンクステート型ルーティングプロトコル。"
    monkeypatch.setattr(glossary,"request_definition",fake)
    glossary._recent.clear()
    try:
        for _ in range(glossary.LIMIT):
            r=client.post(path,json=data,headers=headers)
            assert r.status_code==200 and r.json()["source"]=="ai"
        assert client.post(path,json=data,headers=headers).status_code==429
        assert calls==[("OSPF","ccna","test-key")]*glossary.LIMIT
    finally:
        glossary._recent.clear()
