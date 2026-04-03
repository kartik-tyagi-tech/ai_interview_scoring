import os
import sys

# Ensure project root is importable when running this file directly.
if os.path.dirname(os.path.dirname(os.path.abspath(__file__))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from asr.voice_interface import record_audio, transcribe_audio

audio, sr = record_audio(duration=10)
text = transcribe_audio(audio, sr)

print("Transcribed Text:", text)