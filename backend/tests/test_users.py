import pytest
from fastapi.testclient import TestClient


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_api_v1_health_check(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "v1"}


def test_get_current_user_profile(client):
    response = client.get("/api/v1/users/me")
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "username" in data
    assert "email" in data


def test_update_username(client):
    response = client.patch("/api/v1/users/me", json={"username": "NewName"})
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "NewName"


def test_update_avatar(client):
    response = client.patch("/api/v1/users/me/avatar", json={"avatar_url": "https://example.com/avatar.png"})
    assert response.status_code == 200
    data = response.json()
    assert data["avatar_url"] == "https://example.com/avatar.png"


def test_update_rpg_class(client):
    response = client.patch("/api/v1/users/me/class", json={"rpg_class": "Warrior"})
    assert response.status_code == 200
    data = response.json()
    assert data["rpg_class"] == "Warrior"