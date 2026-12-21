import socket
import threading

def handle_client(connection_socket, client_address):
    try:
        while True:            
            # Receive up to 1024 bytes from the client
            data = connection_socket.recv(1024)

            if not data:
                break

            print(f"Received from {client_address}: {data}")

            # Send a RESP-encoded PONG response
            connection_socket.sendall(b"+PONG\r\n")
            print(f"Sent to {client_address}: PONG")

    finally:
        connection_socket.close()
        print(f"Client disconnected: {client_address}")


def main():
    server_socket = socket.create_server(("localhost", 6379))
    print("Server listening on port 6379")

    try:
        # Accept multiple TCP connections:
        while True:
            
            connection_socket, client_address = server_socket.accept()
            print(f"Client connected: {client_address}")

            client_thread = threading.Thread(target=handle_client, args=(connection_socket, client_address))
            client_thread.start()

    except KeyboardInterrupt:
        print("Shutting down server")

    finally:
        server_socket.close()
        print("Server closed on port 6379")


if __name__ == "__main__":
    main()
