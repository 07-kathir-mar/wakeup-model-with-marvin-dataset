from transformers import pipeline

# Load Whisper model from Hugging Face (you can change the model here)
transcriber = pipeline("automatic-speech-recognition", model="openai/whisper-tiny")

# Path to your audio file (must be WAV, MP3, FLAC, etc.)
audio_path = r"C:\Users\skath\Downloads\WhatsApp Ptt 2025-07-23 at 12.13.30 AM.wav" # Replace with your audio file name

# Transcribe
result = transcriber(audio_path)
print("Transcription:", result["text"])
