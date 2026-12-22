import threading
from dataclasses import dataclass

@dataclass
class Entry:
    value: bytes
    expires_at: float | None = None


data_store: dict[bytes, Entry] = {}
data_store_lock = threading.Lock()