# Redis From Scratch

A Redis-compatible, in-memory key-value database built from scratch in Python.

The project explores database internals, network programming, concurrency, protocol design, and distributed systems by implementing Redis's core functionality and progressively extending it with more advanced features.

## Implemented Features

- **TCP Server** — Socket-based server listening on port `6379`.
- **Concurrent Client Handling** — Multithreaded architecture supporting multiple simultaneous client connections.
- **Persistent Connections** — Multiple commands over a single TCP connection.
- **RESP Protocol** — Parsing and serialization of Redis protocol messages using buffered socket streams.
- **In-Memory Storage** — Thread-safe key-value storage with synchronized access.
- **Key Expiration (TTL)** — Support for `EX` and `PX` expiration options using lazy expiration.
- **Command Dispatching** — Modular and extensible command execution architecture.

### Supported Commands

| Command | Description |
|---|---|
| `PING` | Check server availability. |
| `ECHO` | Return the provided message. |
| `SET` | Store a key-value pair. |
| `GET` | Retrieve a value by its key. |
| `SET ... EX` | Set a key with an expiration in seconds. |
| `SET ... PX` | Set a key with an expiration in milliseconds. |

## Roadmap

### Data Structures

- [x] Strings
- [ ] Lists
- [ ] Sorted Sets
- [ ] Streams
- [ ] Bitmaps
- [ ] Geospatial Commands

### Concurrency and Transactions

- [x] Concurrent client connections
- [x] Thread-safe storage
- [ ] Blocking operations
- [ ] Atomic transactions (`MULTI`, `EXEC`, `DISCARD`)
- [ ] Optimistic locking (`WATCH`)

### Persistence and Distributed Systems

- [ ] RDB persistence — Snapshot-based persistence and recovery
- [ ] AOF persistence — Append-only logging and crash recovery
- [ ] Replication — Leader-follower database synchronization
- [ ] Publish/Subscribe — Real-time message distribution

### Security

- [ ] Client authentication
- [ ] Access control lists (ACLs)

## Project Structure

```text
redis-from-scratch/
├── app/
│   ├── main.py          # TCP server and connection management
│   ├── resp.py          # RESP parsing and serialization
│   ├── commands.py      # Command dispatching and execution
│   └── data_store.py    # In-memory storage and synchronization
└── README.md
```

## Running Locally

Launch the server from the project root:

```bash
uv run --quiet -m app.main
```

Alternatively:

```bash
python -m app.main
```

The server listens on `localhost:6379`.

## Technical Concepts

- TCP networking and socket programming
- Multithreading and synchronization
- Application-layer protocol implementation
- In-memory database architecture
- Data serialization and deserialization
- Data structures and algorithms
- Transaction processing and concurrency control
- Database persistence and recovery
- Distributed systems and replication

## Project Status

Under active development, with core functionality implemented and additional Redis capabilities being added incrementally.
