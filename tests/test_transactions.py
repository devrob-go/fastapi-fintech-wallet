import pytest


@pytest.mark.asyncio
async def test_create_and_process_transaction(client):
    # create two users and wallets
    u1 = (await client.post("/api/v1/users/", json={"email": "c1@example.com", "full_name": "C1"})).json()
    u2 = (await client.post("/api/v1/users/", json={"email": "c2@example.com", "full_name": "C2"})).json()
    w1 = (await client.post("/api/v1/wallets/", json={"owner_id": u1["id"], "currency": "USD"})).json()
    w2 = (await client.post("/api/v1/wallets/", json={"owner_id": u2["id"], "currency": "USD"})).json()

    # deposit to w1
    deposit = (await client.post("/api/v1/transactions/", json={"to_wallet_id": w1["id"], "amount": 100.0})).json()
    pr = await client.post(f"/api/v1/transactions/{deposit['id']}/process")
    assert pr.status_code == 200

    # transfer from w1 to w2
    tx = (await client.post("/api/v1/transactions/", json={
        "from_wallet_id": w1["id"],
        "to_wallet_id": w2["id"],
        "amount": 40.0
    })).json()
    pr2 = await client.post(f"/api/v1/transactions/{tx['id']}/process")
    assert pr2.status_code == 200

    # check balances
    w1r = await client.get(f"/api/v1/wallets/{w1['id']}")
    w2r = await client.get(f"/api/v1/wallets/{w2['id']}")
    assert float(w1r.json()["balance"]) == 60.0
    assert float(w2r.json()["balance"]) == 40.0
