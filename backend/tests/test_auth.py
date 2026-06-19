import pytest


@pytest.mark.asyncio
async def test_register_creates_user(client):
    resp = await client.post(
        "/api/v1/auth/register",
        json={"email": "alice@pulse.dev", "full_name": "Alice", "password": "supersecret123"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "alice@pulse.dev"
    assert "hashed_password" not in body


@pytest.mark.asyncio
async def test_register_duplicate_email_rejected(client):
    payload = {"email": "bob@pulse.dev", "full_name": "Bob", "password": "supersecret123"}
    first = await client.post("/api/v1/auth/register", json=payload)
    second = await client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201
    assert second.status_code == 409


@pytest.mark.asyncio
async def test_login_wrong_password_rejected(client):
    await client.post(
        "/api/v1/auth/register",
        json={"email": "carol@pulse.dev", "full_name": "Carol", "password": "supersecret123"},
    )
    resp = await client.post(
        "/api/v1/auth/login", data={"username": "carol@pulse.dev", "password": "wrongpass"}
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_requires_valid_token(client):
    resp = await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_returns_current_user(client, auth_headers_factory):
    headers = await auth_headers_factory("dave@pulse.dev")
    resp = await client.get("/api/v1/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "dave@pulse.dev"
