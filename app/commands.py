
from app import resp
import threading

data_store: dict[bytes, bytes] = {}
data_store_lock = threading.Lock()

def execute_command(elements: list[bytes]) -> bytes:
    """ Execute a Redis command and return a RESP-encoded response """

    command: bytes = elements[0].upper()

    if command == b"PING":
        return resp.encode_simple_string(b"PONG")

    if command == b"ECHO":
        if len(elements) != 2:
            return b"-ERR wrong number of arguments\r\n"

        return resp.encode_bulk_string(elements[1])

    if command == b"SET":
        if len(elements) != 3:
            return b"-ERR wrong number of arguments\r\n"

        with data_store_lock:
            data_store[elements[1]] = elements[2]
    
        return resp.encode_simple_string(b"OK")

    if command == b"GET":
        if len(elements) != 2:
            return b"-ERR wrong number of arguments\r\n"

        with data_store_lock:
            value = data_store.get(elements[1])

        if value is None:
            return b"$-1\r\n"

        return resp.encode_bulk_string(value)
    
    return b"-ERR unknown command\r\n"