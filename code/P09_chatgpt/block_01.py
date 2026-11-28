
import socket
import pickle
import struct
import threading


HOST = "0.0.0.0"
PORT = 5000
MAX_MESSAGE_SIZE = 64 * 1024 * 1024  # 64 MB


# Example custom class.
# The client must define the same class with the same name.
class Player:
    def __init__(self, name, health, position):
        self.name = name
        self.health = health
        self.position = position

    def __repr__(self):
        return (
            f"Player(name={self.name!r}, "
            f"health={self.health}, "
            f"position={self.position!r})"
        )


def recv_exact(sock, size):
    """Receive exactly `size` bytes from the socket."""

    data = bytearray()

    while len(data) < size:
        chunk = sock.recv(size - len(data))

        if not chunk:
            raise ConnectionError("Connection closed unexpectedly")

        data.extend(chunk)

    return bytes(data)


def recv_object(sock):
    """
    Receive one serialized Python object.

    Protocol:
        8 bytes: payload length
        N bytes: pickle payload
    """

    # Receive the 8-byte message length.
    header = recv_exact(sock, 8)

    message_size = struct.unpack("!Q", header)[0]

    if message_size > MAX_MESSAGE_SIZE:
        raise ValueError(
            f"Message too large: {message_size} bytes"
        )

    # Receive the actual serialized object.
    payload = recv_exact(sock, message_size)

    # Deserialize the object.
    obj = pickle.loads(payload)

    return obj


def handle_client(client_socket, address):
    print(f"[+] Client connected: {address}")

    try:
        while True:
            try:
                obj = recv_object(client_socket)

            except ConnectionError:
                break

            print("\n========== RECEIVED OBJECT ==========")
            print(f"Type: {type(obj)}")
            print(f"Value: {obj}")
            print("====================================")

    except Exception as exc:
        print(f"[!] Error with {address}: {exc}")

    finally:
        client_socket.close()
        print(f"[-] Client disconnected: {address}")


def main():
    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind((HOST, PORT))
    server.listen()

    print(f"Server listening on {HOST}:{PORT}")

    try:
        while True:
            client_socket, address = server.accept()

            # Handle each client independently.
            thread = threading.Thread(
                target=handle_client,
                args=(client_socket, address),
                daemon=True
            )

            thread.start()

    except KeyboardInterrupt:
        print("\nServer shutting down...")

    finally:
        server.close()


if __name__ == "__main__":
    main()
