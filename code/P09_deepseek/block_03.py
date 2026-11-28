# client.py
import socket
import struct
import pickle
import datetime

from models import Person

HOST = "127.0.0.1"
PORT = 65432

# The objects we want to send. Feel free to add more!
objects_to_send = [
    {"name": "Alice", "scores": [95, 88, 92], "active": True},
    [1, 2, [3, 4, {"nested": "yes"}], "hello"],
    Person("Bob", 42),
    {"timestamp": datetime.datetime(2024, 1, 15, 10, 30)},
]


def send_object(sock: socket.socket, obj) -> None:
    """Serialize obj and send it length-prefixed over the socket."""
    payload = pickle.dumps(obj, protocol=pickle.HIGHEST_PROTOCOL)
    header = struct.pack("!I", len(payload))
    sock.sendall(header + payload)

    # wait for ack (1 byte minimum)
    ack = sock.recv(2)
    if ack != b"OK":
        raise RuntimeError(f"Unexpected ack: {ack!r}")


def main():
    with socket.create_connection((HOST, PORT)) as sock:
        print(f"[client] Connected to {HOST}:{PORT}")
        for obj in objects_to_send:
            print(f"[client] Sending: {obj!r}")
            send_object(sock, obj)
    print("[client] Done.")


if __name__ == "__main__":
    main()
