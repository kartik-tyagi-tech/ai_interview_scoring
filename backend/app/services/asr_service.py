import whisper
import tempfile
import os
import subprocess
import numpy as np
import scipy.io.wavfile as wav
import shutil
import time

# Use base model for 10x faster CPU inference without losing much accuracy
whisper_model = whisper.load_model("base")

def transcribe_audio_bytes(audio_bytes):
    # 1. Save incoming WebM
    temp_webm = tempfile.NamedTemporaryFile(delete=False, suffix=".webm")
    temp_wav = temp_webm.name.replace(".webm", ".wav")
    
    try:
        temp_webm.write(audio_bytes)
        temp_webm.close() # Close to allow ffmpeg to read

        # 2. Convert to WAV using ffmpeg (16kHz mono)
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

        # 2b. Backup the WAV file for permanent Research / WER evaluation
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        audio_log_dir = os.path.join(BASE_DIR, "data", "sessions", "audio_logs")
        os.makedirs(audio_log_dir, exist_ok=True)
        
        archive_wav = os.path.join(audio_log_dir, f"recording_{int(time.time())}.wav")
        shutil.copy(temp_wav, archive_wav)
        print(f"✅ Audio permanently archived for research at: {archive_wav}")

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

        print("TRANSCRIPT:", transcript)

        return transcript, audio, archive_wav

    finally:
        # 5. Cleanup guaranteed to run even if ml exception occurs
        if os.path.exists(temp_webm.name):
            os.remove(temp_webm.name)
        if os.path.exists(temp_wav):
            os.remove(temp_wav)