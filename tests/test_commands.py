from collections import deque
import time

import pytest

from app.commands import execute_command
from app.data_store import data_store

NULL_BULK_STRING = b"$-1\r\n"
OK = b"+OK\r\n"
SYNTAX_ERROR = b"-ERR syntax error\r\n"
WRONGTYPE_ERROR = b"-WRONGTYPE Operation against a key holding the wrong kind of value\r\n"


@pytest.fixture(autouse=True)
def clear_data_store():
    """ Each test starts with an empty store """
    data_store.clear()


class FakeClock:
    def __init__(self) -> None:
        self.now = 100.0

    def monotonic(self) -> float:
        return self.now


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> FakeClock:
    """ Replaces time.monotonic, so that tests can move time forward without sleeping """
    fake_clock = FakeClock()
    monkeypatch.setattr(time, "monotonic", fake_clock.monotonic)
    return fake_clock


def run(command: str) -> bytes:
    """ Execute a command written as text, ex: run("SET key value") """
    return execute_command(command.encode().split())


# PING, ECHO and dispatch:

def test_ping():
    assert run("PING") == b"+PONG\r\n"


def test_ping_with_message():
    assert run("PING hello") == b"$5\r\nhello\r\n"


def test_echo():
    assert run("ECHO hello") == b"$5\r\nhello\r\n"


def test_command_name_is_case_insensitive():
    assert run("ping") == b"+PONG\r\n"


def test_unknown_command():
    assert run("FOO") == b"-ERR unknown command\r\n"


@pytest.mark.parametrize("command, name", [
    ("PING a b", b"ping"),
    ("ECHO", b"echo"),
    ("ECHO a b", b"echo"),
    ("SET", b"set"),
    ("SET key", b"set"),
    ("GET", b"get"),
    ("GET a b", b"get"),
    ("RPUSH", b"rpush"),
    ("RPUSH key", b"rpush"),
])
def test_wrong_number_of_arguments(command, name):
    assert run(command) == b"-ERR wrong number of arguments for '" + name + b"' command\r\n"


# SET and GET:

def test_set_then_get():
    assert run("SET key value") == OK
    assert run("GET key") == b"$5\r\nvalue\r\n"


def test_get_missing_key():
    assert run("GET key") == NULL_BULK_STRING


def test_set_replaces_value():
    run("SET key old")
    run("SET key new")

    assert run("GET key") == b"$3\r\nnew\r\n"


@pytest.mark.parametrize("options, error", [
    ("FOO 10", SYNTAX_ERROR),
    ("EX", SYNTAX_ERROR),
    ("EX 10 PX 10", SYNTAX_ERROR),
    ("EX abc", b"-ERR value is not an integer or out of range\r\n"),
    ("EX 0", b"-ERR invalid expire time in 'set' command\r\n"),
    ("PX -1", b"-ERR invalid expire time in 'set' command\r\n"),
])
def test_set_rejects_bad_options(options, error):
    assert run("SET key value " + options) == error
    assert data_store == {}


#  Expiration:

@pytest.mark.parametrize("options, ttl_seconds", [
    ("EX 10", 10),
    ("PX 500", 0.5),
    ("px 500", 0.5),
])
def test_key_expires_when_ttl_ends(clock: FakeClock, options, ttl_seconds):
    start = clock.now
    assert run("SET key value " + options) == OK

    clock.now = start + ttl_seconds - 0.001
    assert run("GET key") == b"$5\r\nvalue\r\n"

    clock.now = start + ttl_seconds
    assert run("GET key") == NULL_BULK_STRING
    assert b"key" not in data_store


def test_set_without_ttl_removes_previous_ttl(clock: FakeClock):
    run("SET key old EX 10")
    run("SET key new")

    clock.now += 11
    assert run("GET key") == b"$3\r\nnew\r\n"


# RPUSH:

def test_rpush_creates_list():
    assert run("RPUSH list a") == b":1\r\n"
    assert data_store[b"list"].value == deque([b"a"])


def test_rpush_creates_list_with_multiple_elements():
    assert run("RPUSH list a b c") == b":3\r\n"
    assert data_store[b"list"].value == deque([b"a", b"b", b"c"])


def test_rpush_appends_to_existing_list():
    assert run("RPUSH list a b c") == b":3\r\n"
    assert run("RPUSH list d e") == b":5\r\n"
    assert data_store[b"list"].value == deque([b"a", b"b", b"c", b"d", b"e"])


def test_rpush_keeps_lists_separate():
    run("RPUSH list1 a")
    run("RPUSH list2 b")

    assert data_store[b"list1"].value == deque([b"a"])
    assert data_store[b"list2"].value == deque([b"b"])


def test_rpush_on_expired_key_creates_list_without_ttl(clock: FakeClock):
    run("SET key value EX 10")
    clock.now += 10

    assert run("RPUSH key a") == b":1\r\n"
    assert data_store[b"key"].value == deque([b"a"])
    assert data_store[b"key"].expires_at is None


# Wrong types:

def test_rpush_on_string_is_rejected():
    run("SET key value")

    assert run("RPUSH key a") == WRONGTYPE_ERROR
    assert run("GET key") == b"$5\r\nvalue\r\n"


def test_get_on_list_is_rejected():
    run("RPUSH list a")

    assert run("GET list") == WRONGTYPE_ERROR
    assert data_store[b"list"].value == deque([b"a"])


def test_set_replaces_list():
    run("RPUSH key a")

    assert run("SET key value") == OK
    assert run("GET key") == b"$5\r\nvalue\r\n"
