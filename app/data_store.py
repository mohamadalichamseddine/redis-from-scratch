from collections import deque
from dataclasses import dataclass
import threading
import time

@dataclass
class Entry:
    value: bytes | deque[bytes]
    expires_at: float | None = None


data_store: dict[bytes, Entry] = {}
data_store_lock = threading.Lock()


def delete_if_expired(key: bytes) -> None:
    """ Delete the key if its TTL has passed. The caller must hold data_store_lock """
    entry = data_store.get(key)

    if entry is not None and entry.expires_at is not None:
        if time.monotonic() >= entry.expires_at:
            del data_store[key]
