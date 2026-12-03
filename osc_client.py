from pythonosc.udp_client import SimpleUDPClient
from settings import HOST_IP, HOST_PORTS


class OSCClient:
    def __init__(self, player):
        if player not in HOST_PORTS:
            raise ValueError("Player must be 'p1' or 'p2'.")

        self.player = player
        self.host_port = HOST_PORTS[player]

        self.client = SimpleUDPClient(
            HOST_IP,
            self.host_port
        )

    def connect(self, ip):
        self.client.send_message("/connect", ip)

    def say_hi(self):
        self.client.send_message("/hi", 1)

    def set_game(self, value):
        self.client.send_message("/setgame", int(value))

    def set_level(self, value):
        self.client.send_message("/setlevel", int(value))

    def set_paddle(self, y):
        self.client.send_message("/setpaddle", float(y))

    def set_big_paddle(self):
        self.client.send_message("/setbigpaddle", 1)