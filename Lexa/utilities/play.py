import sounddevice as sd
import soundfile as sf
import numpy as np
import time


# audioFile = "moaning/1.mp3"

audioFile = input('enter path: ')

# Load entire file into memory
data, samplerate = sf.read(audioFile, dtype="float32")

print("Press Ctrl+C to stop looping audio.")

try:
    while True:
        sd.play(data, samplerate)
        sd.wait()  # wait until playback finishes
except KeyboardInterrupt:
    sd.stop()
    print("\nStopped.")
