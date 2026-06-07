"""
Tests for dict_server.py — server-side request handlers.
The module's global socket / db setup is heavy, so we mock at import time
and test the individual handler functions.
"""
import datetime
import sys
import pytest
from unittest.mock import patch, MagicMock, PropertyMock


# We need to mock the module-level Database instantiation and socket imports
# before importing dict_server.
@pytest.fixture(autouse=True)
def _mock_server_globals(monkeypatch):
    """Fixture that patches dict_server's global `db` before each test."""
    pass  # The module is imported once below; per-test db state is set via dict_server.db


# Patch heavy module-level side effects before first import
_mock_db = MagicMock()
with patch.dict(sys.modules, {}), \
     patch("pymysql.connect", return_value=MagicMock()):
    # Re-import operation so Database doesn't actually connect
    import operation
    with patch.object(operation, "Database", return_value=_mock_db):
        # Now import dict_server — its module-level `db = Database("dict")` will use the mock
        if "dict_server" in sys.modules:
            del sys.modules["dict_server"]
        with patch("pymysql.connect", return_value=MagicMock()):
            import dict_server


@pytest.fixture
def mock_db():
    """Provide a fresh MagicMock db and patch it into dict_server."""
    db = MagicMock()
    dict_server.db = db
    return db


@pytest.fixture
def mock_config():
    """Provide a mock socket connection object."""
    return MagicMock()


class TestAddAccount:
    def test_success(self, mock_db, mock_config):
        mock_db.Search.return_value = True
        dict_server.add_account(["A", "alice", "hash"], mock_config)
        mock_config.send.assert_called_with(b"OK")

    def test_user_exists(self, mock_db, mock_config):
        mock_db.Search.return_value = False
        dict_server.add_account(["A", "alice", "hash"], mock_config)
        mock_config.send.assert_called_once()
        sent = mock_config.send.call_args[0][0]
        assert sent == "用户名已存在".encode()


class TestLog:
    def test_success(self, mock_db, mock_config, monkeypatch):
        mock_db.log.return_value = True
        mock_lock = MagicMock()
        mock_lock.lock.return_value = "hashed_pw"
        monkeypatch.setattr(dict_server, "lock", mock_lock)
        dict_server.log(["L", "alice", "pass"], mock_config)
        mock_config.send.assert_called_with(b"OK")

    def test_failure(self, mock_db, mock_config, monkeypatch):
        mock_db.log.return_value = False
        mock_lock = MagicMock()
        mock_lock.lock.return_value = "hashed_pw"
        monkeypatch.setattr(dict_server, "lock", mock_lock)
        dict_server.log(["L", "alice", "wrongpass"], mock_config)
        sent = mock_config.send.call_args[0][0]
        assert sent == "账号或密码错误".encode()


class TestSearchWord:
    def test_found(self, mock_db, mock_config):
        mock_db.Search_word.return_value = ("hello", "你好")
        dict_server.search_word(["S", "hello"], mock_config)
        mock_config.send.assert_called_once()
        sent = mock_config.send.call_args[0][0]
        assert b"hello" in sent

    def test_not_found(self, mock_db, mock_config):
        mock_db.Search_word.return_value = None
        dict_server.search_word(["S", "xyz"], mock_config)
        sent = mock_config.send.call_args[0][0]
        assert sent == "该单词不存在".encode()


class TestHistory:
    def test_sends_formatted_history(self, mock_db, mock_config):
        mock_db.show_history.return_value = [
            ("hello", "你好", datetime.datetime(2025, 1, 1)),
        ]
        dict_server.History(mock_config)
        sent = mock_config.send.call_args[0][0]
        assert b"hello" in sent

    def test_empty_history(self, mock_db, mock_config):
        mock_db.show_history.return_value = []
        dict_server.History(mock_config)
        mock_config.send.assert_called_once()


class TestRequest:
    def test_quit(self, mock_db, mock_config):
        mock_config.recv.return_value = b"Q"
        dict_server.request(mock_config)
        mock_config.close.assert_called_once()

    def test_empty_data_closes(self, mock_db, mock_config):
        mock_config.recv.return_value = b""
        dict_server.request(mock_config)
        mock_config.close.assert_called_once()

    def test_dispatches_add_account(self, mock_db, mock_config):
        mock_config.recv.side_effect = [b"A alice hash", b""]
        mock_db.Search.return_value = True
        dict_server.request(mock_config)
        mock_config.send.assert_any_call(b"OK")

    def test_dispatches_log(self, mock_db, mock_config, monkeypatch):
        mock_config.recv.side_effect = [b"L alice pass", b""]
        mock_db.log.return_value = True
        mock_lock = MagicMock()
        mock_lock.lock.return_value = "hashed"
        monkeypatch.setattr(dict_server, "lock", mock_lock)
        dict_server.request(mock_config)
        mock_config.send.assert_any_call(b"OK")

    def test_dispatches_search(self, mock_db, mock_config):
        mock_config.recv.side_effect = [b"S hello", b""]
        mock_db.Search_word.return_value = ("hello", "你好")
        dict_server.request(mock_config)
        assert mock_config.send.called

    def test_dispatches_history(self, mock_db, mock_config):
        mock_config.recv.side_effect = [b"H", b""]
        mock_db.show_history.return_value = []
        dict_server.request(mock_config)
        assert mock_config.send.called
