"""
Tests for lock.py — password hashing module.
"""
import hashlib
import pytest
from unittest.mock import patch

import lock


class TestLock:
    def test_returns_md5_hex_string(self):
        result = lock.lock("password", "user")
        assert isinstance(result, str)
        assert len(result) == 32  # MD5 hex digest length

    def test_deterministic(self):
        r1 = lock.lock("pass", "alice")
        r2 = lock.lock("pass", "alice")
        assert r1 == r2

    def test_uses_user_salt_password_order(self):
        # Expected: md5("alice" + "#abc" + "pass")
        expected_input = "alice" + "#abc" + "pass"
        h = hashlib.md5()
        h.update(expected_input.encode())
        expected = h.hexdigest()
        assert lock.lock("pass", "alice") == expected

    def test_different_passwords_differ(self):
        r1 = lock.lock("pass1", "user")
        r2 = lock.lock("pass2", "user")
        assert r1 != r2

    def test_different_users_differ(self):
        r1 = lock.lock("pass", "alice")
        r2 = lock.lock("pass", "bob")
        assert r1 != r2

    def test_custom_salt(self):
        result = lock.lock("pw", "u", salt="!xyz")
        expected_input = "u" + "!xyz" + "pw"
        h = hashlib.md5()
        h.update(expected_input.encode())
        assert result == h.hexdigest()

    def test_default_salt(self):
        # Default salt is "#abc"
        result = lock.lock("pw", "u")
        expected_input = "u" + "#abc" + "pw"
        h = hashlib.md5()
        h.update(expected_input.encode())
        assert result == h.hexdigest()

    def test_empty_password(self):
        result = lock.lock("", "user")
        expected_input = "user" + "#abc" + ""
        h = hashlib.md5()
        h.update(expected_input.encode())
        assert result == h.hexdigest()

    def test_empty_user(self):
        result = lock.lock("pass", "")
        expected_input = "" + "#abc" + "pass"
        h = hashlib.md5()
        h.update(expected_input.encode())
        assert result == h.hexdigest()

    def test_unicode_input(self):
        result = lock.lock("密码", "用户")
        expected_input = "用户" + "#abc" + "密码"
        h = hashlib.md5()
        h.update(expected_input.encode())
        assert result == h.hexdigest()
