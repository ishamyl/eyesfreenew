import queue


class GameState:
    def __init__(self, player):
        self.player = player

        self.game_running = False
        self.level = 1

        self.ball_x = 0
        self.ball_y = 0

        self.p1_paddle = 225
        self.p2_paddle = 225

        self.p1_score = 0
        self.p2_score = 0

        self.last_bounce = None
        self.last_ball_out = None
        self.last_paddle_hit = None

        self.powerup = 0
        self.p1_big_paddle = False
        self.p2_big_paddle = False

        self.connected = False
        self.events = queue.Queue()

    def update_game(self, value):
        self.game_running = bool(int(value))

    def update_level(self, value):
        self.level = int(value)

    def update_ball(self, x, y):
        self.ball_x = float(x)
        self.ball_y = float(y)

    def update_paddles(self, p1, p2):
        self.p1_paddle = float(p1)
        self.p2_paddle = float(p2)

    def update_scores(self, p1, p2):
        self.p1_score = int(p1)
        self.p2_score = int(p2)

    def update_powerup(self, value):
        self.powerup = int(value)
