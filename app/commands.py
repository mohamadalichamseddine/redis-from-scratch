
from app.resp import encode_bulk_string

def execute_command(elements: list[bytes]) -> bytes:
    """ Execute a Redis command and return a RESP-encoded response """

    command: bytes = elements[0].upper()

    if command == b"PING":
        return b"+PONG\r\n"

    if command == b"ECHO":
        if len(elements) != 2:
            return b"-ERR wrong number of arguments\r\n"

        return encode_bulk_string(elements[1])

    return b"-ERR unknown command\r\n"