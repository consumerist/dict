"""
lock.py
加密
"""
import hashlib


def lock(pwd, user, salt="#abc"):
    if not pwd or not user:
        raise ValueError("Password and username must not be empty")
    password = user + salt + pwd
    answer = hashlib.md5()
    answer.update(password.encode())
    return answer.hexdigest()
