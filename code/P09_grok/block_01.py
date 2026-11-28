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


def recv_exact(conn, n):
    """Receive exactly n bytes."""
    data = b""
    while len(data) < n:
        packet = conn.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data


def recv_object(conn):
    """Receive a length-prefixed pickled object."""
    # First 4 bytes = length of the pickled data
    raw_len = recv_exact(conn, 4)
    if raw_len is None:
        return None
    length = struct.unpack("!I", raw_len)[0]

    data = recv_exact(conn, length)
    if data is None:
        return None
    return pickle.loads(data)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(1)
        print(f"Server listening on {HOST}:{PORT}")

        conn, addr = s.accept()
        with conn:
            print(f"Connected by {addr}")
            while True:
                obj = recv_object(conn)
                if obj is None:
                    print("Client disconnected")
                    break
                print(f"Received object: {obj!r}")
                print(f"  Type: {type(obj)}")
                if isinstance(obj, MyClass):
                    print(f"  Attributes -> name={obj.name}, value={obj.value}")
                print("-" * 40)


if __name__ == "__main__":
    main()
