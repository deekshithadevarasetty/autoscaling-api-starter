import os
import tempfile
from fastapi.testclient import TestClient

# Use a temp SQLite DB for unit tests
tmpdir = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = f"sqlite:///{tmpdir.name}/test.db"

from app.main import app  # import after setting env var

def test_health():
    with TestClient(app) as client:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

def test_create_and_list_users():
    with TestClient(app) as client:
        payload = {"name": "Test User", "email": "test@example.com"}
        r = client.post("/users", json=payload)
        assert r.status_code == 200, r.text

        r2 = client.get("/users")
        assert r2.status_code == 200
        users = r2.json()
        assert any(u["email"] == "test@example.com" for u in users)