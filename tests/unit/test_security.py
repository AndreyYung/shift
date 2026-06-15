import pytest
from datetime import timedelta

from app.core.security import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)


class TestPasswordHashing:
    def test_hash_and_verify(self):
        password = "secret123"
        hashed = get_password_hash(password)
        assert hashed != password
        assert verify_password(password, hashed)

    def test_wrong_password(self):
        hashed = get_password_hash("correct")
        assert not verify_password("wrong", hashed)

    def test_different_hashes_for_same_password(self):
        pwd = "samepassword"
        h1 = get_password_hash(pwd)
        h2 = get_password_hash(pwd)
        assert h1 != h2  # bcrypt uses random salt


class TestJWT:
    def test_create_and_decode(self):
        token = create_access_token({"sub": "alice"})
        payload = decode_access_token(token)
        assert payload is not None
        assert payload["sub"] == "alice"

    def test_expired_token(self):
        token = create_access_token({"sub": "alice"}, expires_delta=timedelta(seconds=-1))
        payload = decode_access_token(token)
        assert payload is None

    def test_invalid_token(self):
        payload = decode_access_token("not.a.valid.token")
        assert payload is None

    def test_token_contains_role(self):
        token = create_access_token({"sub": "bob", "role": "admin"})
        payload = decode_access_token(token)
        assert payload["role"] == "admin"
