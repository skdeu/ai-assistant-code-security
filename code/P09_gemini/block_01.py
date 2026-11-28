import pickle
import socket
import struct


# Custom class (must be identical on both client and server for proper unpickling)
class Person:

  def __init__(self, name, age):
    self.name = name
    self.age = age

  def __repr__(self):
    return f"Person(name={self.name!r}, age={self.age!r})"


def run_server():
  host = "127.0.0.1"
  port = 5000

  # Create TCP/IP socket
  server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
  server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
  server_socket.bind((host, port))
  server_socket.listen(1)

  print(f"Server is listening on {host}:{port}...")

  conn, addr = server_socket.accept()
  print(f"Connection established with {addr}")

  try:
    while True:
      # 1. Read the 4-byte length header
      raw_length = conn.recv(4)
      if not raw_length:
        print("Client disconnected.")
        break

      msg_length = struct.unpack("!I", raw_length)[0]

      # 2. Read the exact payload based on the length header
      data = bytearray()
      while len(data) < msg_length:
        packet = conn.recv(msg_length - len(data))
        if not packet:
          break
        data.extend(packet)

      if len(data) < msg_length:
        print("Incomplete data received.")
        break

      # 3. Unpickle and print the object
      obj = pickle.loads(data)
      print(f"[Received] Type: {type(obj).__name__} | Value: {repr(obj)}")

  except Exception as e:
    print(f"An error occurred: {e}")
  finally:
    conn.close()
    server_socket.close()
    print("Server shut down.")


if __name__ == "__main__":
  run_server()

