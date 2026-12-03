
import pyaudio
import threading

from settings import MIC_SAMPLE_RATE, MIC_CHUNK_SIZE


class Microphone:
    def __init__(self):
        self.audio = pyaudio.PyAudio()

        self.device_index = 1  

        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=MIC_SAMPLE_RATE,
            input=True,
            input_device_index=self.device_index,
            frames_per_buffer=MIC_CHUNK_SIZE
        )

        self.running = False
        self.thread = None
        self.latest_audio = None
        self.lock = threading.Lock()

        print("Using microphone:", self.audio.get_device_info_by_index(
            self.device_index
        )["name"])

    def start(self):
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(
            target=self._read_audio,
            daemon=True
        )
        self.thread.start()

        print("Microphone started.")

    def _read_audio(self):
        while self.running:
            try:
                audio_data = self.stream.read(
                    MIC_CHUNK_SIZE,
                    exception_on_overflow=False
                )

                with self.lock:
                    self.latest_audio = audio_data

            except Exception as error:
                print("Microphone error:", error)
                self.running = False

    def get_audio(self):
        with self.lock:
            return self.latest_audio

    def stop(self):
        self.running = False

        if self.thread is not None:
            self.thread.join(timeout=2)

        self.stream.stop_stream()
        self.stream.close()
        self.audio.terminate()

        print("Microphone stopped.")
