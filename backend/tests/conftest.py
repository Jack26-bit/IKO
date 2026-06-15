import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database.database import get_db, Base
from models.user import User
from models.quest import Quest, Difficulty

# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Pre-computed pbkdf2_sha256 hash for "testpass"
TEST_PASSWORD_HASH = "$pbkdf2-sha256$29000$GJhR7nqMsHGv$5nOipSw0cGJHFgTDVPqvPTt4Db9pzUgx3fGY5Sb7EYE"


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_user(db_session):
    user = User(
        email="test@example.com",
        username="TestUser",
        hashed_password=TEST_PASSWORD_HASH,
        level=1,
        xp=0,
        coins=0,
        rpg_class="Novice",
        current_streak=0,
        longest_streak=0,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture(scope="function")
def test_quest(db_session, test_user):
    quest = Quest(
        user_id=test_user.id,
        title="Test Quest",
        description="Test Description",
        category="Focus",
        difficulty=Difficulty.MEDIUM,
        xp_reward=50,
        coin_reward=10,
        is_completed=False,
    )
    db_session.add(quest)
    db_session.commit()
    db_session.refresh(quest)
    return quest