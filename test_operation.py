"""
Tests for operation.py — Database operations module.
All database interactions are mocked via pymysql.
"""
import datetime
import pytest
from unittest.mock import patch, MagicMock, call

# Patch pymysql.connect before importing operation so the module-level code
# in dict_server (which imports operation) doesn't try to connect for real.
with patch("pymysql.connect") as _mock_connect:
    _mock_connect.return_value = MagicMock()
    from operation import Database


@pytest.fixture
def db():
    """Create a Database instance with a fully mocked pymysql connection."""
    with patch("pymysql.connect") as mock_connect:
        mock_conn = MagicMock()
        mock_connect.return_value = mock_conn
        d = Database("testdb")
        d.Cursor()  # sets up self.cur
        yield d


class TestDatabaseInit:
    def test_defaults(self):
        with patch("pymysql.connect") as mc:
            mc.return_value = MagicMock()
            d = Database("mydb")
            mc.assert_called_with(
                host="localhost",
                port=3306,
                user="root",
                password="nsmsmdwyzwy21",
                database="mydb",
                charset="utf8",
            )

    def test_custom_params(self):
        with patch("pymysql.connect") as mc:
            mc.return_value = MagicMock()
            d = Database("mydb", host="h", port=1234, user="u", password="p", charset="latin1")
            mc.assert_called_with(
                host="h",
                port=1234,
                user="u",
                password="p",
                database="mydb",
                charset="latin1",
            )


class TestSearch:
    def test_new_user_insert_succeeds(self, db):
        db.cur.fetchone.return_value = None  # user does not exist
        result = db.Search("alice", "hash123")
        assert result is True
        db.cur.execute.assert_any_call(
            "insert into user (name , password) values (%s,%s)", ["alice", "hash123"]
        )
        db.db.commit.assert_called()

    def test_existing_user_returns_false(self, db):
        db.cur.fetchone.return_value = (1, "alice", "hash123")
        result = db.Search("alice", "hash123")
        assert result is False

    def test_insert_exception_rolls_back(self, db):
        db.cur.fetchone.return_value = None
        db.cur.execute.side_effect = [None, Exception("duplicate")]
        result = db.Search("alice", "hash123")
        assert result is False
        db.db.rollback.assert_called()


class TestLog:
    def test_valid_credentials(self, db):
        db.cur.fetchone.return_value = (1, "alice", "hash123")
        assert db.log("alice", "hash123") is True

    def test_invalid_credentials(self, db):
        db.cur.fetchone.return_value = None
        assert db.log("alice", "wrong") is False


class TestSearchWord:
    def test_word_found(self, db):
        db.cur.fetchone.return_value = ("hello", "你好")
        result = db.Search_word("hello")
        assert result == ("hello", "你好")

    def test_word_not_found(self, db):
        db.cur.fetchone.return_value = None
        result = db.Search_word("nonexistent")
        assert result is None


class TestAddHistory:
    def test_insert_and_commit(self, db):
        now = datetime.datetime(2025, 1, 1, 12, 0, 0)
        db.Add_History("hello", "你好", now)
        db.cur.execute.assert_called_with(
            "insert into history (word,word_explain,search_time) value (%s,%s,%s)",
            ["hello", "你好", now],
        )
        db.db.commit.assert_called()


class TestShowHistory:
    def test_returns_rows(self, db):
        rows = [("hello", "你好", "2025-01-01 12:00:00")]
        db.cur.fetchall.return_value = rows
        result = db.show_history()
        assert result == rows

    def test_empty_history(self, db):
        db.cur.fetchall.return_value = []
        assert db.show_history() == []


class TestClose:
    def test_closes_connection(self, db):
        db.close()
        db.db.close.assert_called_once()
