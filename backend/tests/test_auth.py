import pytest
from api.auth import get_password_hash, verify_password


def test_password_hashing():
    password = "testpassword123"
    hashed = get_password_hash(password)
    
    assert hashed != password
    assert verify_password(password, hashed) == True
    assert verify_password("wrongpassword", hashed) == False


def test_different_passwords_different_hashes():
    password = "testpassword123"
    hash1 = get_password_hash(password)
    hash2 = get_password_hash(password)
    
    # bcrypt generates different hashes each time
    assert hash1 != hash2
    assert verify_password(password, hash1) == True
    assert verify_password(password, hash2) == True


def test_empty_password():
    password = ""
    hashed = get_password_hash(password)
    assert verify_password("", hashed) == True
    assert verify_password("a", hashed) == False