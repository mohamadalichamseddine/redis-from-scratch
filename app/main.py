import socket  # noqa: F401


def main():
    print("[main.py] - main start")

    server_socket = socket.create_server(("localhost", 6379), reuse_port=True)

    # Accept the client TCP connection:
    connection_socket, client_address = server_socket.accept()

    # the Redis Pong command:
    connection_socket.sendall(b"+PONG\r\n") # string "PONG" encoded as a RESP simple string

if __name__ == "__main__":
    main()
