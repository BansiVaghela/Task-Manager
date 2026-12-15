
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from main import create_app
from database import Base


# Create a separate in-memory SQLite database
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)


@pytest.fixture
def client():

    # Create a test application using SQLite
    test_app = create_app(engine=test_engine)

    # Start the application and initialize its test database
    with TestClient(test_app) as test_client:
        yield test_client

    # Clean up database tables after each test
    Base.metadata.drop_all(bind=test_engine)


def test_create_task(client):

    response = client.post(
        "/tasks",
        json={
            "title": "Learn pytest",
            "description": "Write my first API test",
            "completed": False
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["message"] == "Task created successfully"
    assert data["task"]["title"] == "Learn pytest"
    assert data["task"]["description"] == "Write my first API test"
    assert data["task"]["completed"] is False
    assert "id" in data["task"]

def test_get_all_tasks(client):

    # Create a task first
    client.post(
        "/tasks",
        json={
            "title": "Learn Docker",
            "description": "Practice containers",
            "completed": False
        }
    )

    response = client.get("/tasks")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Learn Docker"
    
def test_get_task_by_id(client):

    create_response = client.post(
        "/tasks",
        json={
            "title": "Learn FastAPI",
            "description": "Practice API testing",
            "completed": False
        }
    )

    task_id = create_response.json()["task"]["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["title"] == "Learn FastAPI"
    
def test_update_task(client):

    create_response = client.post(
        "/tasks",
        json={
            "title": "Old title",
            "description": "Old description",
            "completed": False
        }
    )

    task_id = create_response.json()["task"]["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Updated title",
            "description": "Updated description",
            "completed": True
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"
    assert response.json()["completed"] is True

def test_delete_task(client):

    create_response = client.post(
        "/tasks",
        json={
            "title": "Delete me",
            "description": "Testing delete",
            "completed": False
        }
    )

    task_id = create_response.json()["task"]["id"]

    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Task deleted successfully"

    # Verify the task no longer exists
    get_response = client.get(f"/tasks/{task_id}")

    assert get_response.status_code == 404
    

def test_get_nonexistent_task(client):

    response = client.get("/tasks/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_update_nonexistent_task(client):

    response = client.put(
        "/tasks/999",
        json={
            "title": "Updated task",
            "description": "This task does not exist",
            "completed": True
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"
    
def test_delete_nonexistent_task(client):

    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"
    
def test_create_task_with_invalid_data(client):

    response = client.post(
        "/tasks",
        json={
            "description": "Missing title",
            "completed": False
        }
    )

    assert response.status_code == 422