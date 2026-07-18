from settings import get_settings

env = get_settings()
BASE = env.root_path


def test_register(client):
    data = {"email": "email@email.com", "password": "password123", "repeatPassword": "password123"}
    response = client.post(f"{BASE}/register", json=data)
    assert response.status_code == 201
    assert response.json()["email"] == "email@email.com"


def test_login(client):
    response = client.post(
        f"{BASE}/login",
        json={"email": "email@email.com", "password": "password123"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["tokenType"] == "Bearer"
    assert isinstance(body["accessToken"], str) and body["accessToken"]
    assert isinstance(body["refreshToken"], str) and body["refreshToken"]


def test_refresh(client):
    login = client.post(
        f"{BASE}/login",
        json={"email": "email@email.com", "password": "password123"},
    )
    refresh_token = login.json()["refreshToken"]

    response = client.post(f"{BASE}/refresh", json={"refreshToken": refresh_token})
    assert response.status_code == 200
    body = response.json()
    assert body["tokenType"] == "Bearer"
    assert isinstance(body["accessToken"], str) and body["accessToken"]


def test_refresh_fail(client):
    # garbage token
    response = client.post(f"{BASE}/refresh", json={"refreshToken": "not-a-token"})
    assert response.status_code == 401

    # an access token is not accepted on /refresh
    login = client.post(
        f"{BASE}/login",
        json={"email": "email@email.com", "password": "password123"},
    )
    access_token = login.json()["accessToken"]
    response = client.post(f"{BASE}/refresh", json={"refreshToken": access_token})
    assert response.status_code == 401


def test_login_fail(client):
    response = client.post(
        f"{BASE}/login",
        json={"email": "error@error.com", "password": "error123"},
    )
    assert response.status_code == 401


def test_register_fail(client):
    # missing repeatPassword
    response = client.post(f"{BASE}/register", json={"email": "new@email.com", "password": "password123"})
    assert response.status_code == 422

    # email already in use
    data = {"email": "email@email.com", "password": "password123", "repeatPassword": "password123"}
    response = client.post(f"{BASE}/register", json=data)
    assert response.status_code == 400

    # password without a digit
    data = {"email": "new@email.com", "password": "password", "repeatPassword": "password"}
    response = client.post(f"{BASE}/register", json=data)
    assert response.status_code == 422

    # password without a letter
    data = {"email": "new@email.com", "password": "123456789", "repeatPassword": "123456789"}
    response = client.post(f"{BASE}/register", json=data)
    assert response.status_code == 422

    # invalid email
    data = {"email": "email.com", "password": "string123", "repeatPassword": "string123"}
    response = client.post(f"{BASE}/register", json=data)
    assert response.status_code == 422

    # passwords do not match
    data = {"email": "other@email.com", "password": "string123", "repeatPassword": "string1234"}
    response = client.post(f"{BASE}/register", json=data)
    assert response.status_code == 422
