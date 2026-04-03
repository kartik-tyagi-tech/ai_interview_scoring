import numpy as np
import joblib
import os

# Go up 3 levels to reach project root (ai_interview_scoring)
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../")
)

fusion_model_path = os.path.join(BASE_DIR, "models", "fusion_model.pkl")

print("Loading Fusion Model From:", fusion_model_path)

fusion_model = joblib.load(fusion_model_path)

def evaluate_answer_features(clarity, fluency, relevance, confidence, wpm, volume, word_count):
    features = np.array([[clarity, fluency, relevance, confidence, wpm, volume, word_count]])
    final_score = fusion_model.predict(features)[0]
    return float(np.clip(final_score, 1, 5))