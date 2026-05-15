"""Task 11.1 — synchronous unit tests using TestClient."""
import pytest
from fastapi.testclient import TestClient

from main import app, db


@pytest.fixture(autouse=True)
def clear_db():
    db.clear()
    yield
    db.clear()


client = TestClient(app)


class TestCreateUser:
    def test_create_user_returns_201(self):
        resp = client.post("/users", json={"username": "alice", "age": 25})
        assert resp.status_code == 201

    def test_create_user_response_structure(self):
        resp = client.post("/users", json={"username": "bob", "age": 30})
        data = resp.json()
        assert "id" in data
        assert data["username"] == "bob"
        assert data["age"] == 30

    def test_create_multiple_users_have_unique_ids(self):
        r1 = client.post("/users", json={"username": "u1", "age": 20})
        r2 = client.post("/users", json={"username": "u2", "age": 21})
        assert r1.json()["id"] != r2.json()["id"]


class TestGetUser:
    def test_get_existing_user_returns_200(self):
        created = client.post("/users", json={"username": "carol", "age": 28})
        uid = created.json()["id"]
        resp = client.get(f"/users/{uid}")
        assert resp.status_code == 200
        assert resp.json()["username"] == "carol"

    def test_get_nonexistent_user_returns_404(self):
        resp = client.get("/users/99999")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "User not found"


class TestDeleteUser:
    def test_delete_existing_user_returns_204(self):
        created = client.post("/users", json={"username": "dave", "age": 22})
        uid = created.json()["id"]
        resp = client.delete(f"/users/{uid}")
        assert resp.status_code == 204

    def test_deleted_user_is_gone(self):
        created = client.post("/users", json={"username": "eve", "age": 19})
        uid = created.json()["id"]
        client.delete(f"/users/{uid}")
        resp = client.get(f"/users/{uid}")
        assert resp.status_code == 404

    def test_delete_nonexistent_user_returns_404(self):
        resp = client.delete("/users/99999")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "User not found"

    def test_double_delete_returns_404(self):
        created = client.post("/users", json={"username": "frank", "age": 35})
        uid = created.json()["id"]
        client.delete(f"/users/{uid}")
        resp = client.delete(f"/users/{uid}")
        assert resp.status_code == 404
