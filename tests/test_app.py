
import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client


def test_home_route(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.data.decode() == (
        "Welcome to Student Management Application!"
    )


def test_health_route(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "Application is running"
    }
