import pytest


@pytest.mark.asyncio
async def test_create_list_status_change_and_patch_clear(client):
    # register
    r = await client.post("/auth/register", json={"email": "vlad@example.com", "password": "secret123"})
    assert r.status_code == 201

    # login
    r = await client.post(
        "/auth/token",
        data={"username": "vlad@example.com", "password": "secret123"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # create task with description
    r = await client.post("/tasks", headers=headers, json={"title": "100% done", "description": "demo"})
    assert r.status_code == 201
    task_id = r.json()["id"]

    # patch -> clear description
    r = await client.patch(f"/tasks/{task_id}", headers=headers, json={"description": None})
    assert r.status_code == 200
    assert r.json()["description"] is None

    # search q="%" should match only titles containing literal %
    r = await client.post("/tasks", headers=headers, json={"title": "abc"})
    assert r.status_code == 201

    r = await client.get("/tasks", headers=headers, params={"q": "%"})
    assert r.status_code == 200
    titles = [t["title"] for t in r.json()]
    assert "100% done" in titles
    assert "abc" not in titles

    # status change
    r = await client.patch(f"/tasks/{task_id}/status", headers=headers, json={"status": "done"})
    assert r.status_code == 200
    assert r.json()["status"] == "done"
