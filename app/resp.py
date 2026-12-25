from typing import BinaryIO


def parse_command(stream: BinaryIO) -> list[bytes] | None:
    """Parse a RESP array containing bulk strings."""

    # read the array header,  ex: *2\r\n
    header = stream.readline()

    if not header:
        return None

    if not header.startswith(b"*") or not header.endswith(b"\r\n"):
        raise ValueError("Expected RESP array")

    element_count = int(header[1 : -2])

    if element_count <= 0:
        raise ValueError("Invalid command array")

    elements: list[bytes] = []

    for _ in range(element_count):
        # read the bulk string header, ex: $4\r\n
        header = stream.readline()

        if not header or not header.startswith(b"$") or not header.endswith(b"\r\n"):
            raise ValueError("Expected RESP bulk string")

        length = int(header[1 : -2])
        
        if length < 0:
            raise ValueError("Invalid bulk string length")

        # Read the bulk string, ex: ECHO\r\n
        element = stream.read(length)

        if len(element) != length or stream.read(2) != b"\r\n":
            raise ValueError("Incomplete bulk string")

        elements.append(element)

    return elements


def encode_bulk_string(data: bytes) -> bytes:
    """ Convert a byte string into a RESP bulk string """
    length: bytes = str(len(data)).encode()
    return b"$" + length + b"\r\n" + data + b"\r\n"


def encode_simple_string(data: bytes) -> bytes:
    """ Encode a byte string as a RESP simple string """
    return b"+" + data + b"\r\n"


def encode_integer(data: int) -> bytes:
    """ Encode an integer into a RESP integer string """
    return b":" + str(data).encode() + b"\r\n"