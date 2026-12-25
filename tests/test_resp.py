from io import BytesIO

import pytest

from app import resp


# Encoders:

def test_encode_simple_string():
    assert resp.encode_simple_string(b"OK") == b"+OK\r\n"


@pytest.mark.parametrize("data, expected", [
    (b"hello", b"$5\r\nhello\r\n"),
    (b"", b"$0\r\n\r\n"),
])
def test_encode_bulk_string(data, expected):
    assert resp.encode_bulk_string(data) == expected


@pytest.mark.parametrize("number, expected", [
    (0, b":0\r\n"),
    (42, b":42\r\n"),
    (-1, b":-1\r\n"),
])
def test_encode_integer(number, expected):
    assert resp.encode_integer(number) == expected


# parse_command:
# BytesIO is an in-memory file: it stands in for the socket stream

def test_parse_command():
    stream = BytesIO(b"*2\r\n$4\r\nECHO\r\n$5\r\nhello\r\n")

    assert resp.parse_command(stream) == [b"ECHO", b"hello"]


def test_parse_two_commands_from_same_stream():
    stream = BytesIO(b"*1\r\n$4\r\nPING\r\n*2\r\n$3\r\nGET\r\n$1\r\nk\r\n")

    assert resp.parse_command(stream) == [b"PING"]
    assert resp.parse_command(stream) == [b"GET", b"k"]
    assert resp.parse_command(stream) is None


def test_parse_element_containing_crlf():
    stream = BytesIO(b"*2\r\n$4\r\nECHO\r\n$4\r\na\r\nb\r\n")

    assert resp.parse_command(stream) == [b"ECHO", b"a\r\nb"]


def test_parse_empty_stream():
    assert resp.parse_command(BytesIO(b"")) is None


@pytest.mark.parametrize("data", [
    pytest.param(b"PING\r\n", id="not an array"),
    pytest.param(b"*1\n", id="header without CR"),
    pytest.param(b"*abc\r\n", id="element count is not a number"),
    pytest.param(b"*0\r\n", id="zero elements"),
    pytest.param(b"*1\r\n+PING\r\n", id="element is not a bulk string"),
    pytest.param(b"*1\r\n$-1\r\n", id="negative length"),
    pytest.param(b"*2\r\n$4\r\nPING\r\n", id="missing element"),
    pytest.param(b"*1\r\n$4\r\nPI", id="element cut short"),
    pytest.param(b"*1\r\n$2\r\nPING\r\n", id="length too small"),
])
def test_parse_malformed_command(data):
    with pytest.raises(ValueError):
        resp.parse_command(BytesIO(data))
