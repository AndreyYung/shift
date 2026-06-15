import pytest


@pytest.mark.asyncio
async def test_register_success(client):
    resp = await client.post("/api/v1/auth/register", json={
        "username": "alice",
        "email": "alice@test.com",
        "password": "secret",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "alice"
    assert data["role"] == "employee"
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_register_duplicate_username(client):
    payload = {"username": "bob", "email": "bob@test.com", "password": "pass"}
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_login_success(client):
    await client.post("/api/v1/auth/register", json={
        "username": "carol",
        "email": "carol@test.com",
        "password": "mypassword",
    })
    resp = await client.post("/api/v1/auth/login", data={
        "username": "carol",
        "password": "mypassword",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()
    assert resp.json()["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post("/api/v1/auth/register", json={
        "username": "dave",
        "email": "dave@test.com",
        "password": "correct",
    })
    resp = await client.post("/api/v1/auth/login", data={
        "username": "dave",
        "password": "wrong",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_unknown_user(client):
    resp = await client.post("/api/v1/auth/login", data={
        "username": "ghost",
        "password": "pass",
    })
    assert resp.status_code == 401
