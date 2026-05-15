"""Task 11.2 — async unit tests using httpx.AsyncClient + ASGITransport + Faker."""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from faker import Faker

from main import app, db

fake = Faker()


@pytest.fixture(autouse=True)
def clear_db():
    db.clear()
    yield
    db.clear()


@pytest.fixture
def user_payload():
    return {"username": fake.user_name(), "age": fake.random_int(min=1, max=99)}


@pytest_asyncio.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest_asyncio.fixture
async def created_user(async_client, user_payload):
    resp = await async_client.post("/users", json=user_payload)
    return resp.json()


class TestAsyncCreateUser:
    @pytest.mark.asyncio
    async def test_create_user_status_201(self, async_client, user_payload):
        resp = await async_client.post("/users", json=user_payload)
        assert resp.status_code == 201

    @pytest.mark.asyncio
    async def test_create_user_response_fields(self, async_client, user_payload):
        resp = await async_client.post("/users", json=user_payload)
        data = resp.json()
        assert "id" in data
        assert data["username"] == user_payload["username"]
        assert data["age"] == user_payload["age"]

    @pytest.mark.asyncio
    async def test_create_multiple_unique_ids(self, async_client):
        p1 = {"username": fake.user_name(), "age": 25}
        p2 = {"username": fake.user_name(), "age": 30}
        r1 = await async_client.post("/users", json=p1)
        r2 = await async_client.post("/users", json=p2)
        assert r1.json()["id"] != r2.json()["id"]


class TestAsyncGetUser:
    @pytest.mark.asyncio
    async def test_get_existing_user_200(self, async_client, created_user):
        uid = created_user["id"]
        resp = await async_client.get(f"/users/{uid}")
        assert resp.status_code == 200
        assert resp.json()["id"] == uid

    @pytest.mark.asyncio
    async def test_get_nonexistent_user_404(self, async_client):
        resp = await async_client.get("/users/99999")
        assert resp.status_code == 404
        assert resp.json()["detail"] == "User not found"


class TestAsyncDeleteUser:
    @pytest.mark.asyncio
    async def test_delete_existing_user_204(self, async_client, created_user):
        uid = created_user["id"]
        resp = await async_client.delete(f"/users/{uid}")
        assert resp.status_code == 204

    @pytest.mark.asyncio
    async def test_deleted_user_not_found(self, async_client, created_user):
        uid = created_user["id"]
        await async_client.delete(f"/users/{uid}")
        resp = await async_client.get(f"/users/{uid}")
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_double_delete_returns_404(self, async_client, created_user):
        uid = created_user["id"]
        await async_client.delete(f"/users/{uid}")
        resp = await async_client.delete(f"/users/{uid}")
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_nonexistent_user_404(self, async_client):
        resp = await async_client.delete("/users/99999")
        assert resp.status_code == 404
