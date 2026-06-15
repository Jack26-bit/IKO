import pytest
from services.rpg_engine import calculate_xp_for_level, add_xp_to_user, add_coins, update_streak
from models.user import User
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta


def test_calculate_xp_for_level():
    assert calculate_xp_for_level(1) == 100
    assert calculate_xp_for_level(2) == 200
    assert calculate_xp_for_level(10) == 1000


def test_add_xp_to_user_no_level_up(db_session):
    user = User(
        email="test@iko.local",
        username="TestUser",
        hashed_password="test",
        level=1,
        xp=0,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    result = add_xp_to_user(db_session, user, 50)
    
    assert result["leveled_up"] == False
    assert result["new_level"] == 1
    assert result["current_xp"] == 50


def test_add_xp_to_user_level_up(db_session):
    user = User(
        email="test@iko.local",
        username="TestUser",
        hashed_password="test",
        level=1,
        xp=80,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    result = add_xp_to_user(db_session, user, 50)
    
    assert result["leveled_up"] == True
    assert result["new_level"] == 2
    assert result["current_xp"] == 30  # 130 - 100 = 30


def test_add_xp_to_user_multiple_levels(db_session):
    user = User(
        email="test@iko.local",
        username="TestUser",
        hashed_password="test",
        level=1,
        xp=0,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    result = add_xp_to_user(db_session, user, 500)
    
    assert result["leveled_up"] == True
    # 500 XP from level 1: 
    # Level 1->2 needs 100, remaining 400
    # Level 2->3 needs 200, remaining 200
    # Level 3->4 needs 300, not enough
    # So should be level 3 with 200 XP
    assert result["levels_gained"] == 2
    assert result["new_level"] == 3
    assert result["current_xp"] == 200


def test_add_coins(db_session):
    user = User(
        email="test@iko.local",
        username="TestUser",
        hashed_password="test",
        coins=10,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    add_coins(db_session, user, 50)
    
    assert user.coins == 60


def test_update_streak_first_day(db_session):
    user = User(
        email="test@iko.local",
        username="TestUser",
        hashed_password="test",
        current_streak=0,
        longest_streak=0,
        last_active_date=None,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    update_streak(db_session, user)
    
    assert user.current_streak == 1
    assert user.longest_streak == 1
    assert user.last_active_date is not None


def test_update_streak_consecutive_day(db_session):
    yesterday = datetime.now(timezone.utc) - timedelta(days=1)
    user = User(
        email="test@iko.local",
        username="TestUser",
        hashed_password="test",
        current_streak=5,
        longest_streak=10,
        last_active_date=yesterday,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    update_streak(db_session, user)
    
    assert user.current_streak == 6
    assert user.longest_streak == 10


def test_update_streak_missed_day(db_session):
    three_days_ago = datetime.now(timezone.utc) - timedelta(days=3)
    user = User(
        email="test@iko.local",
        username="TestUser",
        hashed_password="test",
        current_streak=5,
        longest_streak=10,
        last_active_date=three_days_ago,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    update_streak(db_session, user)
    
    assert user.current_streak == 1
    assert user.longest_streak == 10


def test_update_streak_same_day(db_session):
    now = datetime.now(timezone.utc)
    user = User(
        email="test@iko.local",
        username="TestUser",
        hashed_password="test",
        current_streak=5,
        longest_streak=10,
        last_active_date=now,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    update_streak(db_session, user)
    
    # Streak shouldn't change if already completed today
    assert user.current_streak == 5
    assert user.longest_streak == 10