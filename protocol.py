"""
protocol.py
Shared message protocol utilities for dict client and server.

Centralises the encode/decode, send/recv, and command build/parse
logic that was previously duplicated across dict_client.py and
dict_server.py.
"""

from config import BUFFER_SIZE

# Response constants
RESP_OK = "OK"


def send_msg(sock, msg):
    """Encode and send a string (or bytes) message over a socket."""
    if isinstance(msg, bytes):
        sock.send(msg)
    else:
        sock.send(msg.encode())


def recv_msg(sock, bufsize=BUFFER_SIZE):
    """Receive raw bytes from socket and return the decoded string.

    Returns an empty string when the connection is closed.
    """
    data = sock.recv(bufsize)
    return data.decode() if data else ""


def build_command(cmd_type, *args):
    """Build a space-separated protocol command string.

    >>> build_command("A", "alice", "s3cret")
    'A alice s3cret'
    """
    return " ".join([cmd_type] + list(args))


def parse_command(raw):
    """Parse a raw protocol string into (cmd_type, [arg, ...]).

    >>> parse_command("L alice s3cret")
    ('L', ['alice', 's3cret'])
    """
    parts = raw.split(" ")
    return parts[0], parts[1:]
