import pytest


@pytest.mark.asyncio
async def test_create_list_and_status_change(client):
    # 1) создаём пользователя
    r = await client.post("/users", json={"email": "vlad@example.com", "password": "secret123"})
    assert r.status_code == 201
    user_id = r.json()["id"]

    headers = {"X-User-Id": user_id}

    # 2) создаём задачу
    r = await client.post("/tasks", headers=headers, json={"title": "First task", "description": "demo"})
    assert r.status_code == 201
    task_id = r.json()["id"]
    assert r.json()["status"] == "new"

    # 3) список задач (фильтрация по статусу new)
    r = await client.get("/tasks", headers=headers, params={"status": "new"})
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["id"] == task_id

    # 4) меняем статус
    r = await client.patch(f"/tasks/{task_id}/status", headers=headers, json={"status": "done"})
    assert r.status_code == 200
    assert r.json()["status"] == "done"

    # 5) фильтр done
    r = await client.get("/tasks", headers=headers, params={"status": "done"})
    assert r.status_code == 200
    assert len(r.json()) == 1
