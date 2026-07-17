from settings import get_settings

env = get_settings()
BASE = env.root_path


def test_health(client):
    response = client.get(f"{BASE}/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
