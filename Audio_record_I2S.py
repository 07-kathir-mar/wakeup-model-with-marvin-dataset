import serial
import wave
import time
import os
from pydub import AudioSegment
import noisereduce as nr
import soundfile as sf

# === CONFIGURATION ===
PORT = "COM14"  # Update to your ESP32's port
BAUD_RATE = 921600
DURATION_SECONDS = 3
SAMPLE_RATE = 16000
CHANNELS = 1
SAMPLE_WIDTH = 2  # 16-bit = 2 bytes

# === SAVE PATH ===
folder_path = r"C:\Users\skath\OneDrive\Desktop\audio Record"
timestamp = int(time.time())
raw_filename = os.path.join(folder_path, f"audio_{timestamp}.wav")
cleaned_filename = os.path.join(folder_path, f"cleaned_audio_{timestamp}.wav")

# === OPEN SERIAL PORT ===
ser = serial.Serial(PORT, BAUD_RATE)
print("Waiting for ESP32 to be ready...")

# Wait for "READY"
while True:
    if ser.in_waiting:
        line = ser.readline().decode().strip()
        print(f"ESP32 says: {line}")
        if line == "READY":
            break

# Send trigger
input("Press ENTER to record 3 seconds of audio...")
ser.write(b"1")
print("Recording...")

# Read data
num_samples = SAMPLE_RATE * DURATION_SECONDS
total_bytes = num_samples * SAMPLE_WIDTH
audio_data = ser.read(total_bytes)

# Save raw .wav
with wave.open(raw_filename, 'wb') as wf:
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(SAMPLE_WIDTH)
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes(audio_data)

print(f"Raw audio saved to: {raw_filename}")

# === PROCESS AUDIO: Volume Boost + Noise Reduction ===
# Step 1: Volume boost with pydub
sound = AudioSegment.from_wav(raw_filename)
boosted = sound + 10  # Boost by 10 dB
boosted_path = raw_filename.replace(".wav", "_boosted.wav")
boosted.export(boosted_path, format="wav")

# Step 2: Noise reduction with noisereduce
data, rate = sf.read(boosted_path)
cleaned = nr.reduce_noise(y=data, sr=rate)
sf.write(cleaned_filename, cleaned, rate)

print(f"Cleaned audio saved to: {cleaned_filename}")
