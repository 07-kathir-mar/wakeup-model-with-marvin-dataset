import pvporcupine
import pyaudio
import struct
import whisper
import wave
import time

# ====== SET THESE VALUES =======
ACCESS_KEY = "your access key"  # 🔑 Replace with your Picovoice access key
KEYWORD_PATH = "C:/Users/skath/OneDrive/Desktop/Extraction/marvin_en_windows_v3_0_0.ppn"
RECORD_SECONDS = 5
OUTPUT_FILE = "output.wav"
# ===============================

# Initialize Porcupine
porcupine = pvporcupine.create(access_key=ACCESS_KEY, keyword_paths=[KEYWORD_PATH])
pa = pyaudio.PyAudio()

audio_stream = pa.open(
    rate=porcupine.sample_rate,
    channels=1,
    format=pyaudio.paInt16,
    input=True,
    frames_per_buffer=porcupine.frame_length,
)

print("🎙️ Listening for 'marvin'... Press Ctrl+C to stop.")

try:
    while True:
        pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
        pcm_unpacked = struct.unpack_from("h" * porcupine.frame_length, pcm)

        keyword_index = porcupine.process(pcm_unpacked)
        if keyword_index >= 0:
            print("✅ Wake word 'marvin' detected!")
            print("🔴 Recording audio for 5 seconds...")

            # Record 5 seconds of audio
            frames = []
            stream = pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=1024,
            )

            for _ in range(0, int(16000 / 1024 * RECORD_SECONDS)):
                data = stream.read(1024)
                frames.append(data)

            stream.stop_stream()
            stream.close()

            # Save as WAV
            wf = wave.open(OUTPUT_FILE, "wb")
            wf.setnchannels(1)
            wf.setsampwidth(pa.get_sample_size(pyaudio.paInt16))
            wf.setframerate(16000)
            wf.writeframes(b"".join(frames))
            wf.close()

            print(f"🎧 Audio recorded to {OUTPUT_FILE}")
            print("🧠 Transcribing with Whisper...")

            # Transcribe with Whisper (local)
            model = whisper.load_model("base")  # or "small", "medium", etc.
            result = model.transcribe(OUTPUT_FILE)
            print("📝 Transcription:")
            print(result["text"])

except KeyboardInterrupt:
    print("🛑 Stopping...")

finally:
    if porcupine:
        porcupine.delete()
    if audio_stream:
        audio_stream.close()
    if pa:
        pa.terminate()
