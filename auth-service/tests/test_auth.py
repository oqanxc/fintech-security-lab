
import os
import sys
from pathlib import Path

import jwt
import pytest

# Make auth-service/app.py importable
AUTH_SERVICE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AUTH_SERVICE_DIR))

# Set isolated test credentials before importing the application
os.environ["JWT_SECRET_KEY"] = "test-secret-key-for-pytest-only-32bytes" # nosec B105
os.environ["AUTH_USERNAME"] = "test-user" # nosec B105
os.environ["AUTH_PASSWORD"] = "test-password" # nosec B105

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_login_with_valid_credentials_returns_jwt(client):
    response = client.post(
        "/api/v1/login",
        json={
            "username": "test-user", # nosec B105
            "password": "test-password" # nosec B105
        }
    )

    assert response.status_code == 200 # nosec B101

    data = response.get_json()

    assert data["status"] == "success" # nosec B101
    assert "token" in data # nosec B101

    # Verify that the returned JWT is valid
    payload = jwt.decode(
        data["token"],
        os.environ["JWT_SECRET_KEY"],
        algorithms=["HS256"]
    )

    assert payload["sub"] == "test-user" # nosec B101
    assert payload["role"] == "fintech_user" # nosec B101




def test_login_with_invalid_credentials_returns_401(client):
    response = client.post(
        "/api/v1/login",
        json={ 
            "username": "test-user", # nosec B105
            "password": "wrong-password" # nosec B105
        }
    )

    assert response.status_code == 401 # nosec B101

    data = response.get_json()

    assert data["status"] == "fail" # nosec B101
    assert "token" not in data # nosec B101



def test_protected_endpoint_with_valid_token_returns_200(client):
    # First, authenticate and obtain a JWT
    login_response = client.post(
        "/api/v1/login",
        json={
            "username": "test-user",
            "password": "test-password"
        }
    )

    token = login_response.get_json()["token"]

    # Then, use the JWT to access the protected endpoint
    response = client.get(
        "/api/v1/protected",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200 # nosec B101

    data = response.get_json()

    assert data["status"] == "success" # nosec B101
    assert data["user"] == "test-user" # nosec B101
    assert data["role"] == "fintech_user" # nosec B101


def test_protected_endpoint_without_token_returns_401(client):
    response = client.get("/api/v1/protected")

    assert response.status_code == 401 # nosec B101

    data = response.get_json()

    assert data["status"] == "fail" # nosec B101
    assert data["message"] == "Authorization header is missing" # nosec B101
