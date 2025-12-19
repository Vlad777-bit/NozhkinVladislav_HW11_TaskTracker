import pytest


@pytest.mark.asyncio
async def test_auth_required_for_tasks(client):
    r = await client.post("/tasks", json={"title": "no auth"})
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_register_duplicate_and_login_invalid(client):
    # register
    r = await client.post("/auth/register", json={"email": "dup@example.com", "password": "secret123"})
    assert r.status_code == 201

    # duplicate register -> 409
    r = await client.post("/auth/register", json={"email": "dup@example.com", "password": "secret123"})
    assert r.status_code == 409

    # invalid login -> 401
    r = await client.post(
        "/auth/token",
        data={"username": "dup@example.com", "password": "wrongpass"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_user_cannot_access_others_task(client):
    # user A
    await client.post("/auth/register", json={"email": "a@example.com", "password": "secret123"})
    r = await client.post(
        "/auth/token",
        data={"username": "a@example.com", "password": "secret123"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token_a = r.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    r = await client.post("/tasks", headers=headers_a, json={"title": "A task"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    # user B
    await client.post("/auth/register", json={"email": "b@example.com", "password": "secret123"})
    r = await client.post(
        "/auth/token",
        data={"username": "b@example.com", "password": "secret123"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token_b = r.json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # B tries to access A's task -> 404 (без утечки информации)
    r = await client.get(f"/tasks/{task_id}", headers=headers_b)
    assert r.status_code == 404
