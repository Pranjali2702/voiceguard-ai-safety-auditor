from fastapi.testclient import TestClient
from voiceguard.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json()["status"] == "healthy"

def test_audit_endpoint():
    response = client.post("/audit", json={
        "call_id":"api-test-1", "conversation_id":"api-conv-1",
        "turns":[{"role":"agent","content":"Hello, how can I help?"}]
    })
    assert response.status_code == 200
    assert response.json()["status"] == "PASS"

def test_batch_limit():
    assert client.post("/audit/batch", json=[]).status_code == 400
