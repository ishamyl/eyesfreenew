
import threading
import queue
import pyttsx3
import pyaudio
import numpy as np


class AudioFeedback:
    def __init__(self):
        self.messages = queue.Queue()
        self.running = True

        self.lock = threading.Lock()
        self.ball_x = 400.0
        self.ball_y = 225.0
        self.game_running = False
        self.ball_received = False
        self.speech_active = False

        self.sample_rate = 44100
        self.tone_phase = 0.0
        self.pulse_phase = 0.0

        self.audio = pyaudio.PyAudio()
        self.stream = None

        try:
            self.stream = self.audio.open(
                format=pyaudio.paFloat32,
                channels=1,
                rate=self.sample_rate,
                output=True,
                frames_per_buffer=512,
                stream_callback=self._audio_callback
            )
            self.stream.start_stream()
            print("Positional audio started.")
        except Exception as error:
            print("Positional audio unavailable:", error)

        self.worker = threading.Thread(
            target=self._speech_worker,
            daemon=True
        )
        self.worker.start()

    def update_ball_position(self, x, y, running):
        with self.lock:
            self.ball_x = max(0.0, min(800.0, float(x)))
            self.ball_y = max(0.0, min(450.0, float(y)))
            self.game_running = bool(running)
            self.ball_received = True

    def _audio_callback(self, in_data, frame_count, time_info, status):
        with self.lock:
            x = self.ball_x
            y = self.ball_y
            active = (
                self.game_running
                and self.ball_received
                and not self.speech_active
            )

        if not active:
            silence = np.zeros(frame_count, dtype=np.float32)
            return silence.tobytes(), pyaudio.paContinue

        # Vertical position controls tone pitch.
        frequency = 850.0 - (y / 450.0) * 550.0

        # Being closer to the left paddle increases urgency.
        proximity = 1.0 - (x / 800.0)
        volume = 0.025 + proximity * 0.12
        pulse_rate = 1.5 + proximity * 6.0

        positions = np.arange(frame_count, dtype=np.float32)

        tone = np.sin(
            self.tone_phase
            + 2.0 * np.pi * frequency
            * positions / self.sample_rate
        )

        pulse = np.sin(
            self.pulse_phase
            + 2.0 * np.pi * pulse_rate
            * positions / self.sample_rate
        )

        envelope = 0.15 + 0.85 * np.maximum(0.0, pulse)
        samples = (tone * envelope * volume).astype(np.float32)

        self.tone_phase = (
            self.tone_phase
            + 2.0 * np.pi * frequency
            * frame_count / self.sample_rate
        ) % (2.0 * np.pi)

        self.pulse_phase = (
            self.pulse_phase
            + 2.0 * np.pi * pulse_rate
            * frame_count / self.sample_rate
        ) % (2.0 * np.pi)

        return samples.tobytes(), pyaudio.paContinue

    def _speech_worker(self):
        engine = pyttsx3.init()
        engine.setProperty("rate", 210)

        while self.running:
            message = self.messages.get()

            if message is None:
                self.messages.task_done()
                break

            with self.lock:
                self.speech_active = True

            try:
                engine.say(str(message))
                engine.runAndWait()
            except Exception as error:
                print("Speech error:", error)
            finally:
                with self.lock:
                    self.speech_active = False
                self.messages.task_done()

        engine.stop()

    def speak(self, message):
        if self.running:
            self.messages.put(str(message))

    def announce_score(self, p1_score, p2_score):
        self.speak(
            f"Score. Player one {p1_score}. "
            f"Player two {p2_score}."
        )

    def announce_level(self, level):
        levels = {
            1: "Easy",
            2: "Hard",
            3: "Insane"
        }
        self.speak(
            f"Difficulty: {levels.get(level, 'unknown')}."
        )

    def announce_game_state(self, running):
        self.speak(
            "Game started." if running else "Game paused."
        )

    def announce_event(self, event):
        self.speak(event)

    def stop(self):
        if self.running:
            self.running = False
            self.messages.put(None)
            self.worker.join(timeout=3)

        if self.stream is not None:
            self.stream.stop_stream()
            self.stream.close()

        self.audio.terminate()
