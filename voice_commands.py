import speech_recognition as sr
import threading
import queue


class VoiceCommands:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        self.commands = queue.Queue()
        self.running = False
        self.thread = None

    def start(self):
        if self.running:
            return

        self.running = True

        self.thread = threading.Thread(
            target=self._listen,
            daemon=True
        )
        self.thread.start()

        print("Voice command listener started.")

    def _listen(self):
        with self.microphone as source:
            print("Calibrating microphone for voice commands...")
            self.recognizer.adjust_for_ambient_noise(
                source,
                duration=1
            )

        while self.running:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(
                        source,
                        timeout=1,
                        phrase_time_limit=3
                    )

                text = self.recognizer.recognize_google(
                    audio
                ).lower()

                print("Heard:", text)

                for command in [
                    "play",
                    "pause",
                    "easy",
                    "hard",
                    "insane",
                    "hi",
                    "big paddle",
                    "quit"
                ]:
                    if command in text:
                        self.commands.put(command)
                        break

            except sr.WaitTimeoutError:
                continue

            except sr.UnknownValueError:
                continue

            except sr.RequestError as error:
                print("Speech recognition service error:", error)

            except Exception as error:
                print("Voice listener error:", error)

    def get_command(self):
        try:
            return self.commands.get_nowait()
        except queue.Empty:
            return None

    def stop(self):
        self.running = False

        if self.thread is not None:
            self.thread.join(timeout=2)

        print("Voice command listener stopped.")
