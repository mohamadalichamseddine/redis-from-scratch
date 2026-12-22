import time

from app import resp
from app.data_store import data_store, data_store_lock, Entry

def _execute_ping(elements: list[bytes]) -> bytes:
    if len(elements) == 1:
        return resp.encode_simple_string(b"PONG")

    if len(elements) == 2:
        return resp.encode_bulk_string(elements[1])

    return b"-ERR wrong number of arguments for 'ping' command\r\n"


def _execute_echo(elements: list[bytes]) -> bytes:
    if len(elements) != 2:
        return b"-ERR wrong number of arguments for 'echo' command\r\n"

    return resp.encode_bulk_string(elements[1])


def _execute_set(elements: list[bytes]) -> bytes:
    if len(elements) < 3:
        return b"-ERR wrong number of arguments for 'set' command\r\n"

    key: bytes = elements[1]
    value: bytes = elements[2]
    options: list[bytes] = elements[3:]

    ttl_ms: int | None = None

    if len(options) % 2 != 0:
        return b"-ERR syntax error\r\n"

    # Parse optional arguments:
    for i in range(0, len(options), 2):
        option: bytes = options[i].upper()

        if option not in (b"PX", b"EX"):
            return b"-ERR syntax error\r\n"

        # Reject multiple expiration options
        if ttl_ms is not None:
            return b"-ERR syntax error\r\n"

        try:
            duration: int = int(options[i + 1])
        except ValueError:
            return b"-ERR value is not an integer or out of range\r\n"

        if duration <= 0:
            return b"-ERR invalid expire time in 'set' command\r\n"
        
        if option == b"EX":
            ttl_ms = duration * 1000
        else:
            ttl_ms = duration

    with data_store_lock:
        expires_at: float | None = None
        if ttl_ms is not None:
            expires_at = time.monotonic() + ttl_ms / 1000.0

        data_store[key] = Entry(value, expires_at)

    return resp.encode_simple_string(b"OK")


def _execute_get(elements: list[bytes]) -> bytes:
    if len(elements) != 2:
        return b"-ERR wrong number of arguments for 'get' command\r\n"

    key: bytes = elements[1]

    with data_store_lock:
        entry = data_store.get(key)

        if entry is None:
            return b"$-1\r\n"

        if entry.expires_at is not None and time.monotonic() >= entry.expires_at:
            del data_store[key]
            return b"$-1\r\n"

        value: bytes = entry.value

    return resp.encode_bulk_string(value)


def execute_command(elements: list[bytes]) -> bytes:
    """ Execute a Redis command and return a RESP-encoded response """
    
    command: bytes = elements[0].upper()

    if command == b"PING":
        return _execute_ping(elements)
    
    if command == b"ECHO":
        return _execute_echo(elements)

    if command == b"SET":
        return _execute_set(elements)

    if command == b"GET":
        return _execute_get(elements)
    
    return b"-ERR unknown command\r\n"