import pytest


@pytest.mark.asyncio
async def test_analytics_summary_and_plot(client):
    # register
    r = await client.post("/auth/register", json={"email": "a@b.com", "password": "secret123"})
    assert r.status_code == 201

    # login
    r = await client.post(
        "/auth/token",
        data={"username": "a@b.com", "password": "secret123"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # create tasks
    await client.post("/tasks", headers=headers, json={"title": "t1"})
    await client.post("/tasks", headers=headers, json={"title": "t2"})
    r = await client.get("/tasks", headers=headers)
    task_id = r.json()[0]["id"]
    await client.patch(f"/tasks/{task_id}/status", headers=headers, json={"status": "done"})

    # summary
    r = await client.get("/analytics/summary", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total_tasks"] == 2
    assert "status_counts" in data
    assert 0.0 <= data["completion_rate"] <= 1.0

    # plot png
    r = await client.get("/analytics/status-plot.png", headers=headers)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("image/png")
    assert len(r.content) > 100  # не пустой файл
