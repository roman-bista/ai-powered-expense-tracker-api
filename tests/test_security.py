"""Tests for password hashing and verification."""

from app.core.security import hash_password, verify_password


def test_password_hash():
    hashed_password = hash_password("Roman@123")

    assert hashed_password != "Roman@123"


def test_verify_correct_password():
    hashed_password = hash_password("Roman@123")

    assert verify_password("Roman@123", hashed_password) is True


def test_verify_wrong_password():
    hashed_password = hash_password("Roman@123")

    assert verify_password("WrongPassword", hashed_password) is False
