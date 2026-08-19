import os
import sys
import joblib
import numpy as np
from sentence_transformers import SentenceTransformer
from scipy.special import expit

# Ensure project root is importable when running this file directly.
if os.path.dirname(os.path.dirname(os.path.abspath(__file__))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_core.features.fluency_features import extract_fluency_features

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

clarity_model = joblib.load(os.path.join(BASE_DIR, "models", "clarity_model.pkl"))
relevance_model = joblib.load(os.path.join(BASE_DIR, "models", "relevance_model.pkl"))
fluency_model = joblib.load(os.path.join(BASE_DIR, "models", "fluency_model.pkl"))

sbert = SentenceTransformer("all-MiniLM-L6-v2")

answer = input("Enter interview answer:\n")

embedding = sbert.encode([answer])
clarity = expit(clarity_model.predict(embedding))[0] * 5
relevance = expit(relevance_model.predict(embedding))[0] * 5

fluency_features = [extract_fluency_features(answer)]
fluency = expit(fluency_model.predict(fluency_features))[0] * 5

print("\nPredicted Communication Scores:")
print("Clarity   :", round(clarity, 2))
print("Fluency   :", round(fluency, 2))
print("Relevance :", round(relevance, 2))

