from __future__ import annotations

from pathlib import Path
from typing import Generator
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from backend.main import app
from backend.database import Base, get_db


TEST_DATABASE_URL = "sqlite+pysqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function", autouse=True)
def setup_db() -> Generator[None, None, None]:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_create_and_get_task():
    payload = {"title": "Test Task", "description": "Desc", "priority": "high"}
    r = client.post("/api/tasks", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["title"] == "Test Task"
    assert data["priority"] == "high"

    task_id = data["id"]

    r = client.get(f"/api/tasks/{task_id}")
    assert r.status_code == 200
    data = r.json()
    assert data["id"] == task_id


def test_list_and_toggle_and_delete():
    # create two tasks
    for i in range(2):
        client.post("/api/tasks", json={"title": f"Task {i}", "priority": "medium"})

    r = client.get("/api/tasks")
    assert r.status_code == 200
    tasks = r.json()
    assert len(tasks) == 2

    first_id = tasks[0]["id"]
    r = client.post(f"/api/tasks/{first_id}/toggle")
    assert r.status_code == 200
    assert r.json()["completed"] is True

    r = client.delete(f"/api/tasks/{first_id}")
    assert r.status_code == 204

    r = client.get("/api/tasks")
    assert len(r.json()) == 1


def test_update_task_partial():
    r = client.post("/api/tasks", json={"title": "Old", "priority": "low"})
    task = r.json()

    r = client.patch(f"/api/tasks/{task['id']}", json={"title": "New", "completed": True})
    assert r.status_code == 200
    updated = r.json()
    assert updated["title"] == "New"
    assert updated["completed"] is True