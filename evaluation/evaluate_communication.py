import os
import sys
import joblib
import numpy as np
from sentence_transformers import SentenceTransformer

# Ensure project root is importable when running this file directly.
if os.path.dirname(os.path.dirname(os.path.abspath(__file__))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from features.fluency_features import extract_fluency_features

# -------------------------
# Load Models
# -------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

clarity_model = joblib.load(os.path.join(BASE_DIR, "models", "clarity_model.pkl"))
fluency_model = joblib.load(os.path.join(BASE_DIR, "models", "fluency_model.pkl"))
relevance_model = joblib.load(os.path.join(BASE_DIR, "models", "relevance_model.pkl"))
fusion_model = joblib.load(os.path.join(BASE_DIR, "models", "fusion_model.pkl"))

sbert = SentenceTransformer("all-MiniLM-L6-v2")


def evaluate_answer(answer_text, audio, duration):

    # -------------------------
    # Basic features
    # -------------------------

    word_count = len(answer_text.split())
    wpm = (word_count / duration) * 60 if duration > 0 else 0
    volume = float(np.mean(np.abs(audio)))

    # -------------------------
    # Communication models
    # -------------------------

    embedding = sbert.encode([answer_text])

    clarity = clarity_model.predict(embedding)[0] * 5
    relevance = relevance_model.predict(embedding)[0] * 5

    fluency_features = [extract_fluency_features(answer_text)]
    fluency = fluency_model.predict(fluency_features)[0] * 5

    clarity = float(np.clip(clarity, 1, 5))
    fluency = float(np.clip(fluency, 1, 5))
    relevance = float(np.clip(relevance, 1, 5))

    # -------------------------
    # Confidence estimation
    # -------------------------

    confidence = 3.0

    if volume < 0.01:
        confidence -= 1.5
    elif volume < 0.02:
        confidence -= 0.7
    else:
        confidence += 0.5

    if wpm < 40:
        confidence -= 0.8
    elif wpm > 140:
        confidence += 0.5

    if word_count < 5:
        confidence -= 1.0

    confidence = float(np.clip(confidence, 1, 5))

    # -------------------------
    # Fusion Prediction
    # -------------------------

    fusion_features = np.array([[
        clarity,
        fluency,
        relevance,
        confidence,
        wpm,
        volume,
        word_count
    ]])

    final_score = fusion_model.predict(fusion_features)[0]
    final_score = float(np.clip(final_score, 1, 5))

    print("Fusion Final Score:", round(final_score, 2))

    return clarity, fluency, relevance, confidence, final_score
