import pvporcupine
import pyaudio
import struct

# ======== SETUP ========
ACCESS_KEY = "your access key"  # <-- Replace this with your actual Picovoice access key

# Path to your downloaded .ppn wake word file
KEYWORD_PATH = "C:/Users/skath/OneDrive/Desktop/Extraction/marvin_en_windows_v3_0_0.ppn"

# ======== INITIALIZE PORCUPINE ========
porcupine = pvporcupine.create(
    access_key=ACCESS_KEY,
    keyword_paths=[KEYWORD_PATH]
)

pa = pyaudio.PyAudio()

audio_stream = pa.open(
    rate=porcupine.sample_rate,
    channels=1,
    format=pyaudio.paInt16,
    input=True,
    frames_per_buffer=porcupine.frame_length
)

print("Listening for 'marvin'... Press Ctrl+C to stop.")

try:
    while True:
        pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
        pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)

        result = porcupine.process(pcm)
        if result >= 0:
            print("✅ Wake word 'marvin' detected!")

except KeyboardInterrupt:
    print("Stopping...")

finally:
    audio_stream.stop_stream()
    audio_stream.close()
    pa.terminate()
    porcupine.delete()
