import pytest


@pytest.mark.asyncio
async def test_create_and_get_wallet(client):
    # create user first
    ur = await client.post("/api/v1/users/", json={"email": "bob@example.com", "full_name": "Bob"})
    user_id = ur.json()["id"]

    payload = {"owner_id": user_id, "currency": "USD"}
    r = await client.post("/api/v1/wallets/", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    wallet_id = data["id"]

    r = await client.get(f"/api/v1/wallets/{wallet_id}")
    assert r.status_code == 200
    assert r.json()["id"] == wallet_id
