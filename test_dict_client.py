"""
Tests for dict_client.py — client-side functions.
All network I/O and user input are mocked.
"""
import pytest
from unittest.mock import patch, MagicMock, call

import dict_client


@pytest.fixture
def mock_socket():
    return MagicMock()


class TestSearchWord:
    def test_sends_query_and_prints(self, mock_socket, capsys):
        mock_socket.recv.return_value = "你好".encode()
        with patch("builtins.input", return_value="hello"):
            dict_client.search_word(mock_socket)
        mock_socket.send.assert_called_with(b"S hello")
        captured = capsys.readouterr()
        assert "你好" in captured.out


class TestHistory:
    def test_sends_H_and_prints(self, mock_socket, capsys):
        mock_socket.recv.return_value = "hello 你好 2025-01-01".encode()
        dict_client.history(mock_socket)
        mock_socket.send.assert_called_with(b"H")
        captured = capsys.readouterr()
        assert "hello" in captured.out


class TestIndex:
    def test_search_word_option(self, mock_socket):
        with patch("builtins.input", side_effect=["1", "3"]), \
             patch.object(dict_client, "search_word") as mock_sw:
            dict_client.index(mock_socket)
            mock_sw.assert_called_once_with(mock_socket)

    def test_history_option(self, mock_socket):
        with patch("builtins.input", side_effect=["2", "3"]), \
             patch.object(dict_client, "history") as mock_hist:
            dict_client.index(mock_socket)
            mock_hist.assert_called_once_with(mock_socket)

    def test_logout_option(self, mock_socket):
        with patch("builtins.input", return_value="3"):
            dict_client.index(mock_socket)


class TestLog:
    def test_successful_login(self, mock_socket):
        mock_socket.recv.return_value = b"OK"
        with patch("builtins.input", return_value="alice"), \
             patch("getpass.getpass", return_value="pass"), \
             patch.object(dict_client, "index") as mock_index:
            dict_client.log(mock_socket)
        mock_socket.send.assert_called()
        mock_index.assert_called_once_with(mock_socket)

    def test_failed_then_success(self, mock_socket, capsys):
        mock_socket.recv.side_effect = [b"FAIL", b"OK"]
        with patch("builtins.input", side_effect=["alice", "bob"]), \
             patch("getpass.getpass", side_effect=["wrong", "correct"]), \
             patch.object(dict_client, "index"):
            dict_client.log(mock_socket)
        assert mock_socket.send.call_count == 2
        captured = capsys.readouterr()
        assert "错误" in captured.out


class TestMain:
    def test_quit(self, monkeypatch):
        mock_sock = MagicMock()
        monkeypatch.setattr(dict_client, "socket", lambda: mock_sock)
        with patch("builtins.input", return_value="3"):
            dict_client.main()
        mock_sock.send.assert_called_with(b"Q")
        mock_sock.close.assert_called_once()

    def test_register_then_quit(self, monkeypatch):
        mock_sock = MagicMock()
        mock_sock.recv.return_value = b"OK"
        monkeypatch.setattr(dict_client, "socket", lambda: mock_sock)
        mock_lock = MagicMock()
        mock_lock.lock.return_value = "hashed"
        monkeypatch.setattr(dict_client, "lock", mock_lock)
        with patch("builtins.input", side_effect=["1", "alice", "3"]), \
             patch("getpass.getpass", side_effect=["pass", "pass"]):
            dict_client.main()
        mock_sock.close.assert_called_once()

    def test_login_then_quit(self, monkeypatch):
        mock_sock = MagicMock()
        mock_sock.recv.return_value = b"OK"
        monkeypatch.setattr(dict_client, "socket", lambda: mock_sock)
        with patch("builtins.input", side_effect=["2", "alice", "3", "3"]), \
             patch("getpass.getpass", return_value="pass"), \
             patch.object(dict_client, "index"):
            dict_client.main()
        mock_sock.close.assert_called_once()
