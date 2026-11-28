
import socket
import pickle
import struct


HOST = "127.0.0.1"
PORT = 5000


# Example custom class.
# Must match the server's class definition.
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


def send_object(sock, obj):
    """
    Serialize and send one Python object.

    Protocol:
        8 bytes: payload length
        N bytes: pickle payload
    """

    # Serialize the object.
    payload = pickle.dumps(
        obj,
        protocol=pickle.HIGHEST_PROTOCOL
    )

    # Encode payload size as an unsigned 64-bit integer.
    header = struct.pack("!Q", len(payload))

    # Send header and payload together.
    sock.sendall(header + payload)


def main():
    client = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    try:
        client.connect((HOST, PORT))

        print(f"Connected to {HOST}:{PORT}")

        # 1. Send a dictionary.
        data = {
            "type": "player_update",
            "player_id": 42,
            "health": 100,
            "position": {
                "x": 10.5,
                "y": 20.0,
                "z": 5.0
            }
        }

        send_object(client, data)
        print("Sent dictionary")

        # 2. Send a list.
        data = [
            10,
            20,
            30,
            "hello",
            {"enabled": True}
        ]

        send_object(client, data)
        print("Sent list")

        # 3. Send a custom class instance.
        player = Player(
            name="Knight",
            health=150,
            position={
                "x": 100,
                "y": 200,
                "z": 0
            }
        )

        send_object(client, player)
        print("Sent Player instance")

        # 4. Send a nested structure containing objects.
        data = {
            "players": [
                Player("Knight", 150, {"x": 1, "y": 2}),
                Player("Mage", 80, {"x": 5, "y": 6})
            ],
            "metadata": {
                "game": "MyGame",
                "version": 1
            }
        }

        send_object(client, data)
        print("Sent nested object")

    except Exception as exc:
        print(f"Client error: {exc}")

    finally:
        client.close()


if __name__ == "__main__":
    main()
