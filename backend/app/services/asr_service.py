import whisper
import tempfile
import os
import subprocess
import numpy as np
import scipy.io.wavfile as wav

# Use same model as terminal version
whisper_model = whisper.load_model("medium")

def transcribe_audio_bytes(audio_bytes):
    # 1. Save incoming WebM
    with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_webm:
        temp_webm.write(audio_bytes)
        temp_webm.flush()

        # 2. Convert to WAV using ffmpeg (16kHz mono)
        temp_wav = temp_webm.name.replace(".webm", ".wav")

        subprocess.run([
            "ffmpeg",
            "-y",
            "-i", temp_webm.name,
            "-ar", "16000",
            "-ac", "1",
            temp_wav
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        print("Converted WAV exists:", os.path.exists(temp_wav))
        print("WAV file size:", os.path.getsize(temp_wav) if os.path.exists(temp_wav) else 0)

        # 3. Read WAV like terminal version
        sample_rate, audio = wav.read(temp_wav)
        print("Audio mean amplitude:", np.mean(np.abs(audio)))
        print("First 10 audio samples:", audio[:10])

        # Convert to float32 like sounddevice pipeline
        audio = audio.astype(np.float32) / 32767.0

        # 4. Transcribe exactly like terminal version
        result = whisper_model.transcribe(
            temp_wav,
            language="en",
            fp16=False
        )

        transcript = result["text"].strip()

    # Cleanup
    os.remove(temp_webm.name)
    if os.path.exists(temp_wav):
        os.remove(temp_wav)

    print("TRANSCRIPT:", transcript)

    return transcript, audio