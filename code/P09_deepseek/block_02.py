# server.py
import socket
import struct
import pickle
import threading

from models import Person  # noqa: F401  (needed so unpickling can find the class)

HOST = "127.0.0.1"
PORT = 65432


def recv_exact(conn: socket.socket, n: int) -> bytes:
    """Receive exactly n bytes from the socket, or raise ConnectionError."""
    buf = bytearray()
    while len(buf) < n:
        chunk = conn.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("Client disconnected")
        buf.extend(chunk)
    return bytes(buf)


def handle_client(conn: socket.socket, addr):
    print(f"[server] Connected by {addr}")
    try:
        while True:
            # 1) read the 4-byte length header
            header = recv_exact(conn, 4)
            (length,) = struct.unpack("!I", header)

            # 2) read exactly `length` bytes of pickled data
            payload = recv_exact(conn, length)

            # 3) deserialize and print
            obj = pickle.loads(payload)
            print(f"[server] Received from {addr}: {obj!r}")

            # 4) send a simple acknowledgement
            conn.sendall(b"OK")
    except (ConnectionError, EOFError):
        print(f"[server] {addr} disconnected")
    except Exception as e:
        print(f"[server] Error with {addr}: {e!r}")
    finally:
        conn.close()


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORT))
        srv.listen()
        print(f"[server] Listening on {HOST}:{PORT}")
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()
