import pickle
import socket
import struct

from models import Person, Point

HOST = "127.0.0.1"
PORT = 5000


def send_msg(sock, obj):
    """Pickle an object and send it with a 4-byte length prefix."""
    data = pickle.dumps(obj, protocol=pickle.HIGHEST_PROTOCOL)
    sock.sendall(struct.pack("!I", len(data)) + data)


def main():
    messages = [
        {"type": "greeting", "text": "hello", "count": 3},
        [1, 2, 3, "four", 5.0],
        Person("Alice", 30),
        {"location": Point(10, 20), "people": [Person("Bob", 25), Person("Carol", 41)]},
    ]

    with socket.create_connection((HOST, PORT)) as sock:
        for msg in messages:
            send_msg(sock, msg)
        print(f"Sent {len(messages)} messages.")


if __name__ == "__main__":
    main()
