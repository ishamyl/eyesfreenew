from pythonosc.dispatcher import Dispatcher
from pythonosc.osc_server import ThreadingOSCUDPServer

from settings import PLAYER_PORTS


class OSCServer:
    def __init__(self, player, game_state):
        if player not in PLAYER_PORTS:
            raise ValueError("Player must be 'p1' or 'p2'.")

        self.player = player
        self.game_state = game_state
        self.previous_ball_y = None
        self.ball_direction = "unknown"

        self.dispatcher = Dispatcher()

        self.dispatcher.map("/hi", self.on_hi)
        self.dispatcher.map("/game", self.on_game)
        self.dispatcher.map("/level", self.on_level)
        self.dispatcher.map("/ball", self.on_ball)
        self.dispatcher.map("/paddle", self.on_paddle)
        self.dispatcher.map("/ballbounce", self.on_ballbounce)
        self.dispatcher.map("/ballout", self.on_ballout)
        self.dispatcher.map("/hitpaddle", self.on_hitpaddle)
        self.dispatcher.map("/scores", self.on_scores)
        self.dispatcher.map("/powerup", self.on_powerup)
        self.dispatcher.map("/p1bigpaddle", self.on_p1bigpaddle)
        self.dispatcher.map("/p2bigpaddle", self.on_p2bigpaddle)

        self.server = ThreadingOSCUDPServer(
            ("127.0.0.1", PLAYER_PORTS[player]),
            self.dispatcher
        )

    def collision_snapshot(self):
        return (
            float(self.game_state.ball_y),
            self.ball_direction
        )

    def on_hi(self, address, *args):
        print("Host connection confirmed.")
        self.game_state.connected = True

    def on_game(self, address, value, *args):
        self.game_state.update_game(value)

    def on_level(self, address, value, *args):
        self.game_state.update_level(value)

    def on_ball(self, address, x, y, *args):
        y = float(y)

        if self.previous_ball_y is not None:
            if y < self.previous_ball_y:
                self.ball_direction = "up"
            elif y > self.previous_ball_y:
                self.ball_direction = "down"

        self.previous_ball_y = y
        self.game_state.update_ball(x, y)

    def on_paddle(self, address, p1, p2, *args):
        self.game_state.update_paddles(p1, p2)

    def on_ballbounce(self, address, value, *args):
        value = int(value)
        self.game_state.last_bounce = value

        y, direction = self.collision_snapshot()
        self.game_state.events.put(
            ("bounce", value, y, direction)
        )

    def on_ballout(self, address, value, *args):
        value = int(value)
        self.game_state.last_ball_out = value
        self.game_state.events.put(("ballout", value))

    def on_hitpaddle(self, address, value, *args):
        value = int(value)
        self.game_state.last_paddle_hit = value

        y, direction = self.collision_snapshot()
        self.game_state.events.put(
            ("paddlehit", value, y, direction)
        )

    def on_scores(self, address, p1, p2, *args):
        self.game_state.update_scores(p1, p2)

    def on_powerup(self, address, value, *args):
        self.game_state.update_powerup(value)
        self.game_state.events.put(("powerup", int(value)))

    def on_p1bigpaddle(self, address, *args):
        self.game_state.p1_big_paddle = True
        self.game_state.events.put(("bigpaddle", 1))

    def on_p2bigpaddle(self, address, *args):
        self.game_state.p2_big_paddle = True
        self.game_state.events.put(("bigpaddle", 2))

    def start(self):
        print(
            f"Listening for host updates on port "
            f"{PLAYER_PORTS[self.player]}..."
        )
        self.server.serve_forever()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()