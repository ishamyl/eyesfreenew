HOST_IP = "127.0.0.1"

HOST_PORTS = {
    "p1": 5005,
    "p2": 5006,
}

PLAYER_PORTS = {
    "p1": 5007,
    "p2": 5008,
}

SCREEN_HEIGHT = 500
PADDLE_MIN = 0
PADDLE_MAX = 450
PADDLE_START = 225

MIC_SAMPLE_RATE = 44100
MIC_CHUNK_SIZE = 1024

VOLUME_THRESHOLD = 0.015

VOICE_COMMANDS = [
    "play",
    "pause",
    "easy",
    "hard",
    "insane",
    "hi",
    "big paddle",
    "quit",
]


HUMAN_PLAYER = "p1"
AI_ENABLED = True
AI_PLAYER = "p2"

AI_UPDATE_INTERVAL = 0.05