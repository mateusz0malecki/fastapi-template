from settings import get_settings

env = get_settings()
BASE = env.root_path


def test_get_users(client):
    data = {"email": "test@test.com", "password": "password123", "repeatPassword": "password123"}
    client.post(f"{BASE}/register", json=data)
    response = client.get(f"{BASE}/users")
    assert response.status_code == 200
    assert len(response.json()["records"]) >= 1


def test_get_myself(client):
    response = client.get(f"{BASE}/users/self")
    assert response.status_code == 200
    assert response.json()["email"] == "email@email.com"
    assert response.json()["isAdmin"] is True


def test_read_user_by_id(client):
    user_id = client.get(f"{BASE}/users").json()["records"][0]["id"]
    response = client.get(f"{BASE}/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_edit_admin_status(client):
    user_id = client.get(f"{BASE}/users").json()["records"][0]["id"]
    before = client.get(f"{BASE}/users/{user_id}").json()["isAdmin"]
    response = client.patch(f"{BASE}/users/{user_id}/admin")
    assert response.status_code == 202
    assert response.json()["isAdmin"] is (not before)


def test_deactivate_user(client):
    user_id = client.get(f"{BASE}/users").json()["records"][0]["id"]
    response = client.patch(f"{BASE}/users/{user_id}/deactivate")
    assert response.status_code == 202
    assert response.json()["isActive"] is False
    assert response.json()["isAdmin"] is False


def test_delete_user(client):
    data = {"email": "todelete@test.com", "password": "password123", "repeatPassword": "password123"}
    client.post(f"{BASE}/register", json=data)
    records = client.get(f"{BASE}/users").json()["records"]
    user_id = next(u["id"] for u in records if u["email"] == "todelete@test.com")
    response = client.delete(f"{BASE}/users/{user_id}")
    assert response.status_code == 204


def test_edit_myself_fail(client):
    # passwords do not match
    response = client.put(f"{BASE}/users/self", json={"password": "string123", "repeatPassword": "string1234"})
    assert response.status_code == 422
    # invalid password pattern
    response = client.put(f"{BASE}/users/self", json={"password": "string", "repeatPassword": "string"})
    assert response.status_code == 422
    # invalid email
    response = client.put(f"{BASE}/users/self", json={"email": "example.com"})
    assert response.status_code == 422
