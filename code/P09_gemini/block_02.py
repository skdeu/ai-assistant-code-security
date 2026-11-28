import pickle
import socket
import struct
import time


# Custom class definition
class Person:

  def __init__(self, name, age):
    self.name = name
    self.age = age

  def __repr__(self):
    return f"Person(name={self.name!r}, age={self.age!r})"


def run_client():
  host = "127.0.0.1"
  port = 5000

  client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
  client_socket.connect((host, port))
  print(f"Connected to server at {host}:{port}")

  # Define the Python objects to send
  objects_to_send = [
      ["apple", "banana", "cherry"],  # A List
      {"user": "Alice", "role": "admin", "active": True},  # A Dict
      Person("Bob Smith", 30),  # A Custom Class Instance
  ]

  try:
    for obj in objects_to_send:
      # 1. Serialize the object into bytes using pickle
      serialized_data = pickle.dumps(obj)

      # 2. Pack the data length into a 4-byte header (network byte order)
      length_prefix = struct.pack("!I", len(serialized_data))

      # 3. Send length header + serialized object data
      client_socket.sendall(length_prefix + serialized_data)
      print(f"[Sent] Type: {type(obj).__name__} | Value: {repr(obj)}")

      # Pause briefly between sends
      time.sleep(1)

  finally:
    client_socket.close()
    print("Connection closed.")


if __name__ == "__main__":
  run_client()

