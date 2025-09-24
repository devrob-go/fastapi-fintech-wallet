import pytest


@pytest.mark.asyncio
async def test_create_and_get_user(client):
    payload = {"email": "alice@example.com", "full_name": "Alice"}
    r = await client.post("/api/v1/users/", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["email"] == payload["email"]
    user_id = data["id"]

    r = await client.get(f"/api/v1/users/{user_id}")
    assert r.status_code == 200
    assert r.json()["id"] == user_id


@pytest.mark.asyncio
async def test_list_users(client):
    r = await client.get("/api/v1/users/")
    assert r.status_code == 200
    assert isinstance(r.json(), list)
