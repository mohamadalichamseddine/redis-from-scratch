
import socket
import threading

from app import resp
from app import commands

def handle_client(connection_socket: socket.socket, client_address: tuple[str, int]) -> None:
    try:
        # buffered wrapper around connection_socket.
        # stream is directly connected to a blocking TCP socket.
        with connection_socket.makefile("rb") as stream:
            while True:            
                elements = resp.parse_command(stream)
                print(f"Received from {client_address}: {elements}")

                if elements is None:
                    break

                # Execute the command and send the RESP-encoded response
                response = commands.execute_command(elements)
                connection_socket.sendall(response)
                print(f"Sent to {client_address}: {response}")

    except (ValueError, OSError) as error:
        print(f"Client error: {error}")

    finally:
        connection_socket.close()
        print(f"Client disconnected: {client_address}")


def main() -> None:
    server_socket = socket.create_server(("localhost", 6379))
    print("Server listening on port 6379")

    try:
        # Accept multiple TCP connections:
        while True:
            
            connection_socket, client_address = server_socket.accept()
            print(f"Client connected: {client_address}")

            client_thread = threading.Thread(target=handle_client, 
                                             args=(connection_socket, client_address), 
                                             daemon=True)
            client_thread.start()

    except KeyboardInterrupt:
        print("Shutting down server")

    finally:
        server_socket.close()
        print("Server closed on port 6379")


if __name__ == "__main__":
    main()
