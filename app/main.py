import socket  # noqa: F401


def main():
    print("[main.py] - main start")

    server_socket = socket.create_server(("localhost", 6379))
    print("Server listening on port 6379")

    # Accept the client TCP connection:
    connection_socket, client_address = server_socket.accept()
    print(f"Client connected: {client_address}")

    while True:
        data = connection_socket.recv(1024) # read data from a client connection (1024 bytes of data)

        if not data:
            break

        print(f"Received: {data}")

        # send a Pong command:
        connection_socket.sendall(b"+PONG\r\n")
        print("Sent: PONG")

    connection_socket.close()
    print(f"Closing connection: {client_address}")
    server_socket.close()
    print("Closing server on port 6379")



if __name__ == "__main__":
    main()
