import sys
import time
import threading

from settings import (
    PADDLE_MIN,
    PADDLE_MAX,
    VOLUME_THRESHOLD,
    AI_PLAYER,
    AI_ENABLED,
    AI_UPDATE_INTERVAL
)

from game_state import GameState
from osc_client import OSCClient
from osc_server import OSCServer
from microphone import Microphone
from pitch_detection import volume_from_sound, pitch_from_fft
from voice_commands import VoiceCommands
from audio_feedback import AudioFeedback


MIN_HUM_PITCH = 80
MAX_HUM_PITCH = 300
SCREEN_HEIGHT = 450


def pitch_to_paddle(pitch):
    pitch = max(MIN_HUM_PITCH, min(MAX_HUM_PITCH, pitch))
    proportion = (pitch - MIN_HUM_PITCH) / (
        MAX_HUM_PITCH - MIN_HUM_PITCH
    )
    return PADDLE_MAX - proportion * (PADDLE_MAX - PADDLE_MIN)


def ai_paddle_position(ball_y):
    return max(PADDLE_MIN, min(PADDLE_MAX, ball_y))


def announce_game_events(state, feedback):
    while not state.events.empty():
        try:
            event_data = state.events.get_nowait()
        except Exception:
            break

        event = event_data[0]
        value = event_data[1]

        if event in ("bounce", "paddlehit"):
            ball_y = event_data[2]
            direction = event_data[3]

            position = int(
                max(0, min(450, ball_y)) / 450 * 100
            )

            if event == "bounce":
                wall = "top" if value == 1 else "bottom"
                feedback.speak(
                    f"{wall} wall. {position} percent down. {direction}."
                )

            else:
                paddle = "Player one" if value == 1 else "Player two"
                feedback.speak(
                    f"{paddle} paddle hit. "
                    f"{position} percent down. {direction}."
                )

        elif event == "ballout":
            feedback.speak(
                "Player two scores."
                if value == 1 else "Player one scores."
            )

        elif event == "powerup":
            messages = {
                1: "Player one freeze powerup.",
                2: "Player two freeze powerup.",
                3: "Player one big paddle available.",
                4: "Player two big paddle available."
            }
            feedback.speak(messages.get(value, "Powerup activated."))

        elif event == "bigpaddle":
            feedback.speak(
                "Player one big paddle activated."
                if value == 1 else "Player two big paddle activated."
            )

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("p1", "p2"):
        print("Usage: python main.py p1 or python main.py p2")
        return

    player = sys.argv[1]
    is_ai = player == AI_PLAYER and AI_ENABLED

    print(f"Starting Pong audio player: {player}")

    state = GameState(player)
    client = OSCClient(player)
    server = OSCServer(player, state)
    feedback = AudioFeedback()

    microphone = None
    voice = None

    if not is_ai:
        microphone = Microphone()
        voice = VoiceCommands()

    server_thread = threading.Thread(target=server.start, daemon=True)
    server_thread.start()

    time.sleep(0.5)
    client.connect("127.0.0.1")
    client.say_hi()

    if not is_ai:
        microphone.start()
        voice.start()
        feedback.speak(
            "Player one connected. Hum at different pitches to move your paddle. "
            "Say play to start."
        )
    else:
        print("AI opponent connected.")

    previous_ball_y = state.ball_y
    last_direction = "unknown"

    previous_scores = (state.p1_score, state.p2_score)
    previous_level = state.level
    previous_game_state = state.game_running

    last_paddle_update = 0
    last_ai_update = 0

    running = True

    try:
        while running:

            current_time = time.time()

            if not is_ai:
                feedback.update_ball_position(
                    state.ball_x,
                    state.ball_y,
                    state.game_running
                )

            ball_y = state.ball_y

            if ball_y < previous_ball_y:
                last_direction = "up"
            elif ball_y > previous_ball_y:
                last_direction = "down"

            previous_ball_y = ball_y

            if not is_ai:
                audio_data = microphone.get_audio()

                if audio_data is not None:
                    volume = volume_from_sound(audio_data)

                    if volume >= VOLUME_THRESHOLD:
                        pitch = pitch_from_fft(audio_data)

                        if pitch is not None:
                            paddle_position = pitch_to_paddle(pitch)

                            if current_time - last_paddle_update >= 0.04:
                                client.set_paddle(paddle_position)
                                last_paddle_update = current_time

                command = voice.get_command()

                if command == "play":
                    client.set_game(1)
                    feedback.speak("Game started.")

                elif command == "pause":
                    client.set_game(0)
                    feedback.speak("Game paused.")

                elif command == "easy":
                    client.set_level(1)
                    feedback.speak("Easy level selected.")

                elif command == "hard":
                    client.set_level(2)
                    feedback.speak("Hard level selected.")

                elif command == "insane":
                    client.set_level(3)
                    feedback.speak("Insane level selected.")

                elif command == "hi":
                    client.say_hi()
                    feedback.speak("Hello.")

                elif command == "big paddle":
                    print("BIG PADDLE COMMAND RECEIVED")
                    client.set_big_paddle()
                    feedback.speak("Big paddle activated")

                elif command == "quit":
                    feedback.speak("Goodbye.")
                    running = False

            else:
                if current_time - last_ai_update >= AI_UPDATE_INTERVAL:
                    client.set_paddle(ai_paddle_position(state.ball_y))
                    last_ai_update = current_time

            if not is_ai:
                # Paddle-hit events now trigger position announcements.
                announce_game_events(state, feedback)

                scores = (state.p1_score, state.p2_score)
                if scores != previous_scores:
                    feedback.announce_score(*scores)
                    previous_scores = scores

                if state.level != previous_level:
                    feedback.announce_level(state.level)
                    previous_level = state.level

                if state.game_running != previous_game_state:
                    feedback.announce_game_state(state.game_running)
                    previous_game_state = state.game_running

            time.sleep(0.01)

    except KeyboardInterrupt:
        print("Stopping Pong audio player.")

    finally:
        if voice is not None:
            voice.stop()
        if microphone is not None:
            microphone.stop()
        feedback.stop()
        server.stop()
        print("Pong audio player stopped.")


if __name__ == "__main__":
    main()