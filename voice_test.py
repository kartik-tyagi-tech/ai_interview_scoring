from asr.voice_interface import record_audio, transcribe_audio

audio, sr = record_audio(duration=10)
text = transcribe_audio(audio, sr)

print("Transcribed Text:", text)