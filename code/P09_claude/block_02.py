import pickle
import socket
import struct
import threading
import pprint

import models  # noqa: F401  (must be importable so the classes can be unpickled)

HOST = "127.0.0.1"
PORT = 5000
MAX_MESSAGE_SIZE = 100 * 1024 * 1024  # 100 MB safety limit


def recv_exact(sock, n):
    """Read exactly n bytes from the socket, or return None if the connection closes."""
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            return None
        buf.extend(chunk)
    return bytes(buf)


def recv_msg(sock):
    """Receive one length-prefixed pickled object. Returns (ok, obj)."""
    header = recv_exact(sock, 4)
    if header is None:
        return False, None
    (length,) = struct.unpack("!I", header)
    if length > MAX_MESSAGE_SIZE:
        raise ValueError(f"Message too large: {length} bytes")
    data = recv_exact(sock, length)
    if data is None:
        return False, None
    return True, pickle.loads(data)


def handle_client(conn, addr):
    print(f"[+] Connected: {addr}")
    try:
        while True:
            ok, obj = recv_msg(conn)
            if not ok:
                break
            print(f"--- Received from {addr} ---")
            pprint.pprint(obj)
            print()
    except Exception as e:
        print(f"[!] Error with {addr}: {e}")
    finally:
        conn.close()
        print(f"[-] Disconnected: {addr}")


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"Server listening on {HOST}:{PORT}")
        while True:
            conn, addr = server.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()
