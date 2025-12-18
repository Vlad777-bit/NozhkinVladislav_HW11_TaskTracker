import pytest


@pytest.mark.asyncio
async def test_create_list_and_status_change(client):
    # 1) register
    r = await client.post("/auth/register", json={"email": "vlad@example.com", "password": "secret123"})
    assert r.status_code == 201

    # 2) login -> token (OAuth2 form)
    r = await client.post(
        "/auth/token",
        data={"username": "vlad@example.com", "password": "secret123"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    # 3) create task
    r = await client.post("/tasks", headers=headers, json={"title": "First task", "description": "demo"})
    assert r.status_code == 201
    task_id = r.json()["id"]
    assert r.json()["status"] == "new"

    # 4) list with filter new
    r = await client.get("/tasks", headers=headers, params={"status": "new"})
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["id"] == task_id

    # 5) change status
    r = await client.patch(f"/tasks/{task_id}/status", headers=headers, json={"status": "done"})
    assert r.status_code == 200
    assert r.json()["status"] == "done"

    # 6) filter done
    r = await client.get("/tasks", headers=headers, params={"status": "done"})
    assert r.status_code == 200
    assert len(r.json()) == 1
