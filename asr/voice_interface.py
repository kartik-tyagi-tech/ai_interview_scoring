import sounddevice as sd
import numpy as np
import whisper
import scipy.io.wavfile as wav
import torch
import pygame
import edge_tts
import asyncio
import tempfile
import os

# Load Whisper model once
whisper_model = whisper.load_model("medium",device="cuda")

print("Whisper using device:", "cuda" if torch.cuda.is_available() else "cpu")

# Text-to-speech engine

pygame.mixer.init()

def speak(text):

    async def _generate():
        communicate = edge_tts.Communicate(
            text,
            voice="en-US-AriaNeural"
        )

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
            temp_path = f.name

        await communicate.save(temp_path)
        return temp_path

    temp_path = asyncio.run(_generate())

    pygame.mixer.music.load(temp_path)
    pygame.mixer.music.play()

    # Wait until audio finishes
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.music.unload()
    os.remove(temp_path)


def record_audio(duration=8, sample_rate=16000):
    print("Recording...")
    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=16000,
        channels=1,
        dtype='float32'
    )
    sd.wait()
    print("Recording finished.")
    return audio, sample_rate


def transcribe_audio(audio, sample_rate):

    temp_path = tempfile.mktemp(suffix=".wav")

    wav.write(temp_path, sample_rate, (audio * 32767).astype(np.int16))

    result = whisper_model.transcribe(
        temp_path,
        language="en",
        fp16=True
    )

    # Safely delete file after transcription
    try:
        os.remove(temp_path)
    except PermissionError:
        pass

    return result["text"]