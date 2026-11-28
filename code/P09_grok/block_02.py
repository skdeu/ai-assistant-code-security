import socket
import pickle
import struct

HOST = "127.0.0.1"
PORT = 65432

class MyClass:
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def __repr__(self):
        return f"MyClass(name={self.name!r}, value={self.value!r})"


def send_object(sock, obj):
    """Send a length-prefixed pickled object."""
    data = pickle.dumps(obj)
    # 4-byte big-endian length prefix
    sock.sendall(struct.pack("!I", len(data)) + data)


def main():
    # Objects we will send
    objects = [
        {"name": "Alice", "age": 30, "skills": ["python", "sockets"]},
        [1, 2, 3, "hello", {"nested": True}],
        MyClass("example", 42),
        MyClass("another", [10, 20, 30]),
        {"mixed": [MyClass("inside", 99), "string", 3.14]},
    ]

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        print(f"Connected to {HOST}:{PORT}")

        for obj in objects:
            print(f"Sending: {obj!r}")
            send_object(s, obj)

        print("All objects sent. Closing connection.")


if __name__ == "__main__":
    main()
