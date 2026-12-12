
import os
import sys
from pathlib import Path
import datetime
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
            "username": "test-user", # nosec B105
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


def test_protected_endpoint_with_tampered_token_returns_401(client):
    login_response = client.post(
        "/api/v1/login",
        json={
            "username": "test-user",    # nosec B105
            "password": "test-password"  # nosec B105
        }
    )

    token = login_response.get_json()["token"]

    # Modify the JWT
    tampered_token = token[:-1] + (
        "A" if token[-1] != "A" else "B"
    )

    response = client.get(
        "/api/v1/protected",
        headers={
            "Authorization": f"Bearer {tampered_token}"
        }
    )

    assert response.status_code == 401 # nosec B101



def test_protected_endpoint_with_expired_token_returns_401(client):
    expired_payload = {
        "sub": "test-user",
        "role": "fintech_user",
        "exp": datetime.datetime.now(datetime.timezone.utc)
              - datetime.timedelta(hours=1)
    }

    expired_token = jwt.encode(
        expired_payload,
        os.environ["JWT_SECRET_KEY"],
        algorithm="HS256"
    )

    response = client.get(
        "/api/v1/protected",
        headers={
            "Authorization": f"Bearer {expired_token}"
        }
    )

    assert response.status_code == 401

    data = response.get_json()

    assert data["status"] == "fail"
    assert data["message"] == "Invalid or expired token"



def test_admin_endpoint_denies_regular_user(client):
    login_response = client.post(
        "/api/v1/login",
        json={
            "username": "test-user",
            "password": "test-password"
        }
    )

    token = login_response.get_json()["token"]

    response = client.get(
        "/api/v1/admin",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403

    data = response.get_json()
    assert data["message"] == "Admin privileges required"

def test_admin_endpoint_denies_regular_user(client):
    login_response = client.post(
        "/api/v1/login",
        json={
            "username": "test-user",
            "password": "test-password"
        }
    )

    token = login_response.get_json()["token"]

    response = client.get(
        "/api/v1/admin",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403

    data = response.get_json()
    assert data["message"] == "Admin privileges required"


def test_admin_endpoint_allows_admin(client):
    admin_payload = {
        "sub": "admin-user",
        "role": "admin",
        "exp": datetime.datetime.now(datetime.timezone.utc)
              + datetime.timedelta(hours=1)
    }

    admin_token = jwt.encode(
        admin_payload,
        os.environ["JWT_SECRET_KEY"],
        algorithm="HS256"
    )

    response = client.get(
        "/api/v1/admin",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200

    data = response.get_json()
    assert data["message"] == "Admin access granted"