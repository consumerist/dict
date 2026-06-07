"""
lock.py
加密
"""
import hashlib
import os


def lock(pwd, user, salt=None):
    """Hash a password using SHA-256 with a per-user salt.

    If no salt is provided, one is generated randomly (for new accounts).
    The returned string is formatted as: salt_hex$hash_hex
    """
    if salt is None:
        salt = os.urandom(16).hex()
    password = salt + user + pwd
    answer = hashlib.sha256(password.encode())
    return f"{salt}${answer.hexdigest()}"


def verify(pwd, user, stored_hash):
    """Verify a password against a stored hash."""
    if "$" not in stored_hash:
        # Legacy MD5 hash (for backward compatibility during migration)
        legacy = _legacy_md5(pwd, user)
        return legacy == stored_hash
    salt, _ = stored_hash.split("$", 1)
    return lock(pwd, user, salt=salt) == stored_hash


def _legacy_md5(pwd, user, salt="#abc"):
    """Legacy MD5 hashing kept only for migration verification."""
    password = user + salt + pwd
    answer = hashlib.md5()
    answer.update(password.encode())
    return answer.hexdigest()
