import asyncio
import websockets
import pyaudio
import struct
import wave
import whisper
import time
import pvporcupine
from collections import deque

# === CONFIG ===
ACCESS_KEY = "bujECGBNEBbXHM5DR0a66RtbESBbCbEMBuozUGK2CfQMc1uc39Bkvw=="  # Picovoice key
KEYWORD_PATH = "C:/Users/skath/OneDrive/Desktop/Extraction/marvin_en_windows_v3_0_0.ppn"  # ✅ Correct path
RECORD_SECONDS = 7
OUTPUT_FILE = "output.wav"
SAMPLE_RATE = 16000
SAMPLE_WIDTH = 2
CHANNELS = 1
CHUNK_SIZE = 1024  # Number of bytes per audio read

# === PyAudio Setup ===
p = pyaudio.PyAudio()

# === Porcupine Setup ===
porcupine = pvporcupine.create(
    access_key=ACCESS_KEY,
    keyword_paths=[KEYWORD_PATH]
)

# === Whisper Model (load once) ===
whisper_model = whisper.load_model("small")  # Use "tiny", "base", "small", etc.

# === State ===
recording = False
buffer = deque()  # Save audio chunks here to feed Porcupine
frames_to_record = int(SAMPLE_RATE / CHUNK_SIZE * RECORD_SECONDS)


async def handle_audio(websocket):
    global recording
    print("🎧 ESP32 client connected. Streaming started.")

    buffer.clear()
    audio_chunks = []

    try:
        while True:
            data = await websocket.recv()
            buffer.append(data)

            # Flatten the buffer for Porcupine
            pcm = b''.join(buffer)[-porcupine.frame_length * SAMPLE_WIDTH:]
            if len(pcm) < porcupine.frame_length * SAMPLE_WIDTH:
                continue

            pcm_unpacked = struct.unpack_from("h" * porcupine.frame_length, pcm)
            keyword_index = porcupine.process(pcm_unpacked)

            if keyword_index >= 0 and not recording:
                print("✅ Wake word 'marvin' detected!")
                print("🔴 Recording 5 seconds of audio...")

                recording = True
                audio_chunks = []

                for _ in range(frames_to_record):
                    chunk = await websocket.recv()
                    audio_chunks.append(chunk)

                # Save to WAV
                wf = wave.open(OUTPUT_FILE, "wb")
                wf.setnchannels(CHANNELS)
                wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
                wf.setframerate(SAMPLE_RATE)
                wf.writeframes(b''.join(audio_chunks))
                wf.close()

                print(f"🎧 Audio recorded to {OUTPUT_FILE}")
                print("🧠 Transcribing with Whisper...")

                result = whisper_model.transcribe(OUTPUT_FILE, language="en")  # Added English language setting
                print("📝 Transcription:")
                print(result["text"])
                recording = False

    except websockets.exceptions.ConnectionClosed:
        print("🔌 ESP32 client disconnected.")
    finally:
        pass


# === WebSocket Server ===
async def start_server():
    print("🚀 WebSocket server started at ws://0.0.0.0:8765")
    async with websockets.serve(handle_audio, "0.0.0.0", 8765):
        await asyncio.Future()


# === Main Entry ===
if __name__ == "__main__":
    try:
        asyncio.run(start_server())
    except KeyboardInterrupt:
        print("🛑 Exiting...")
    finally:
        if porcupine:
            porcupine.delete()
        if p:
            p.terminate()
