import os
import sys

# Add project root to path (Depth: scripts/training/ -> ai_interview_scoring/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)

import pandas as pd
import numpy as np
import joblib

from sentence_transformers import SentenceTransformer
from sklearn.ensemble import RandomForestRegressor

# Import custom logic
from ai_core.evaluation.relevance import compute_relevance
from ai_core.evaluation.clarity import compute_grammar_score
from ai_core.evaluation.fluency import compute_filler_score
from ai_core.features.fluency_features import extract_fluency_features

print("Loading dataset...")

# Hook directly into the high-fidelity communication dataset
dataset_path = os.path.join(BASE_DIR, "data", "raw", "communication_dataset.csv")
df = pd.read_csv(dataset_path)

print("Rows:", len(df))

# Load embedding model
sbert = SentenceTransformer("all-MiniLM-L6-v2")

X = []
y = []

for _, row in df.iterrows():
    question = row["question"]
    answer = row["answer"]

    # -------------------------
    # Features (Dynamically generated for verification)
    # -------------------------

    word_count = len(str(answer).split())
    duration = 12
    wpm = (word_count / duration) * 60 if duration > 0 else 0
    volume = 0.05  # simulated (since no real audio in dataset)

    # Clarity (grammar-based)
    clarity = compute_grammar_score(answer)

    # Relevance (semantic)
    relevance = compute_relevance(question, answer)

    # Fluency (filler-based)
    fluency = compute_filler_score(answer)

    # Confidence (simulated logic)
    confidence = 3.0

    if word_count < 5:
        confidence -= 1.0
    if wpm < 40:
        confidence -= 0.5

    confidence = np.clip(confidence, 1, 5)

    # -------------------------
    # Feature vector
    # -------------------------

    features = [
        clarity,
        fluency,
        relevance,
        confidence,
        wpm,
        volume,
        word_count
    ]

    X.append(features)

    # Grab the actual human-like target directly from the dataset instead of averaging
    target = float(row["final_score"])
    y.append(target)

X = np.array(X)
y = np.array(y)

print("Training Basic Random Forest model...")

model = RandomForestRegressor(n_estimators=200, random_state=42)
model.fit(X, y)

# Save model
model_path = os.path.join(BASE_DIR, "models", "fusion_model_basic_rf.pkl")
joblib.dump(model, model_path)

print("✅ New baseline RF fusion model trained and saved to:", model_path)