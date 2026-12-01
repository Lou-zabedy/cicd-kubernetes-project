import pytest

from app import main


@pytest.fixture(autouse=True)
def clean_state():
    main.TASKS.clear()
    main._next_id = 1


@pytest.fixture
def client():
    return main.app.test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_version(client):
    r = client.get("/version")
    assert r.status_code == 200
    assert "version" in r.get_json()


def test_create_and_get_task(client):
    r = client.post("/tasks", json={"title": "write report"})
    assert r.status_code == 201
    task_id = r.get_json()["id"]
    r = client.get(f"/tasks/{task_id}")
    assert r.status_code == 200
    assert r.get_json()["title"] == "write report"


def test_create_task_requires_title(client):
    assert client.post("/tasks", json={}).status_code == 400


def test_delete_task(client):
    task_id = client.post("/tasks", json={"title": "x"}).get_json()["id"]
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404
