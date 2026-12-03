import numpy as np


def volume_from_sound(audio_data):
    if audio_data is None:
        return 0.0

    samples = np.frombuffer(audio_data, dtype=np.int16)

    if len(samples) == 0:
        return 0.0

    samples = samples.astype(np.float32) / 32768.0

    return float(np.sqrt(np.mean(samples ** 2)))


def pitch_from_fft(audio_data, sample_rate=44100):
    if audio_data is None:
        return None

    samples = np.frombuffer(audio_data, dtype=np.int16)

    if len(samples) < 2:
        return None

    samples = samples.astype(np.float32)

    # Remove the average value.
    samples -= np.mean(samples)

    # Ignore very quiet audio.
    if np.max(np.abs(samples)) < 100:
        return None

    # Apply a window to reduce FFT edge effects.
    samples *= np.hanning(len(samples))

    spectrum = np.abs(np.fft.rfft(samples))
    frequencies = np.fft.rfftfreq(
        len(samples),
        d=1.0 / sample_rate
    )

    # Ignore frequencies below 60 Hz.
    spectrum[frequencies < 60] = 0

    peak_index = int(np.argmax(spectrum))

    pitch = float(frequencies[peak_index])

    if pitch <= 0:
        return None

    return pitch
