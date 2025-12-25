import asyncio
import websockets
import pyaudio

# === Audio Format (Match ESP32 Output) ===
SAMPLE_RATE = 16000        # 16 kHz
SAMPLE_WIDTH = 2           # 16-bit PCM = 2 bytes
CHANNELS = 1               # Mono
CHUNK_SIZE = 1024          # How much we write to speaker at a time

# === PyAudio Setup ===
p = pyaudio.PyAudio()

stream = p.open(
    format=p.get_format_from_width(SAMPLE_WIDTH),
    channels=CHANNELS,
    rate=SAMPLE_RATE,
    output=True,
    frames_per_buffer=CHUNK_SIZE,
)

# === WebSocket Audio Handler ===
async def handle_audio(websocket):
    print("🎧 Client connected. Streaming to speaker...")

    try:
        async for message in websocket:
            stream.write(message)  # Play received audio chunk live
    except websockets.exceptions.ConnectionClosed:
        print("\n🔌 Connection closed.")

# === Start WebSocket Server ===
async def start_server():
    print("🚀 WebSocket server started at ws://0.0.0.0:8765")
    async with websockets.serve(handle_audio, "0.0.0.0", 8765):
        await asyncio.Future()

if __name__ == "__main__":
    try:
        asyncio.run(start_server())
    except KeyboardInterrupt:
        print("🛑 Exiting...")
    finally:
        stream.stop_stream()
        stream.close()
        p.terminate()
