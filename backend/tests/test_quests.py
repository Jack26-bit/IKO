import pytest
from fastapi.testclient import TestClient


def test_list_quests_empty(client):
    response = client.get("/api/v1/quests/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_quest(client):
    response = client.post("/api/v1/quests/", json={
        "title": "New Quest",
        "description": "Quest Description",
        "category": "Focus",
        "difficulty": "medium",
        "xp_reward": 50,
        "coin_reward": 10,
    })
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New Quest"
    assert data["category"] == "Focus"
    assert data["xp_reward"] == 50
    assert data["is_completed"] == False


def test_create_completed_quest(client):
    response = client.post("/api/v1/quests/", json={
        "title": "Completed Quest",
        "category": "Health",
        "difficulty": "easy",
        "xp_reward": 25,
        "coin_reward": 5,
        "is_completed": True,
    })
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Completed Quest"
    assert data["is_completed"] == True


def test_get_quests(client, test_quest):
    response = client.get("/api/v1/quests/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Test Quest"


def test_update_quest(client, test_quest):
    response = client.patch(f"/api/v1/quests/{test_quest.id}", json={
        "title": "Updated Quest",
        "xp_reward": 100,
    })
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Quest"
    assert data["xp_reward"] == 100


def test_complete_quest(client, test_quest):
    response = client.patch(f"/api/v1/quests/{test_quest.id}/complete")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Quest completed"
    assert data["quest"]["is_completed"] == True
    assert "rpg_updates" in data
    assert data["rpg_updates"]["leveled_up"] == False


def test_complete_quest_already_completed(client, test_quest, db_session):
    # Mark as completed first
    test_quest.is_completed = True
    db_session.commit()
    
    response = client.patch(f"/api/v1/quests/{test_quest.id}/complete")
    assert response.status_code == 400
    assert response.json()["detail"] == "Quest is already completed"


def test_delete_quest(client, test_quest):
    response = client.delete(f"/api/v1/quests/{test_quest.id}")
    assert response.status_code == 200
    assert response.json()["message"] == "Quest deleted successfully"
    
    # Verify it's deleted
    response = client.get("/api/v1/quests/")
    assert response.json() == []


def test_complete_quest_gives_xp_and_level_up(client, test_user, db_session):
    # Create a quest with enough XP to level up
    from models.quest import Quest, Difficulty
    quest = Quest(
        user_id=test_user.id,
        title="Big Quest",
        category="Focus",
        difficulty=Difficulty.EPIC,
        xp_reward=500,
        coin_reward=100,
    )
    db_session.add(quest)
    db_session.commit()
    db_session.refresh(quest)
    
    response = client.patch(f"/api/v1/quests/{quest.id}/complete")
    assert response.status_code == 200
    data = response.json()
    assert data["rpg_updates"]["leveled_up"] == True
    assert data["rpg_updates"]["levels_gained"] >= 1