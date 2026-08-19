import jiwer
import tempfile
import os
import sys

# Add parent to path for relative imports if needed later
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def benchmark_wer(ground_truth_text: str, whisper_predicted_text: str):
    """
    Measures the Word Error Rate (WER) of a predicted transcript vs its ground truth.
    Lower is better (0.0 = perfect match).
    """
    
    # Normalize texts (lowercase, remove excess whitespace) to strictly compare words
    truth = ground_truth_text.lower().strip()
    prediction = whisper_predicted_text.lower().strip()
    
    wer = jiwer.wer(truth, prediction)
    mer = jiwer.mer(truth, prediction)
    wil = jiwer.wil(truth, prediction)
    
    print("=" * 50)
    print("🗣️  Speech-to-Text Benchmark Results")
    print("=" * 50)
    print(f"Ground Truth : {truth}")
    print(f"Whisper ASR  : {prediction}")
    print("-" * 50)
    print(f"Word Error Rate : {wer * 100:.1f}%")
    print(f"Match Error Rate: {mer * 100:.1f}%")
    print(f"Word Info Lost  : {wil * 100:.1f}%")
    print("=" * 50)
    
if __name__ == "__main__":
    print("--- Testing WER Measurement Script ---")
    
    # Example test
    human_transcript = "I built the backend using FastAPI and PostgreSQL, ensuring scalable microservices architecture."
    # Simulating a Whisper ASR misunderstanding: "FastAPI" -> "fast api", "microservices" -> "macro services"
    whisper_transcript = "I built the backend using fast API and PostgreSQL, ensuring a scalable macro services architecture."
    
    benchmark_wer(human_transcript, whisper_transcript)
