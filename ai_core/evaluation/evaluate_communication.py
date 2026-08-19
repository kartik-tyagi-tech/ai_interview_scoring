import os
import sys
import joblib
import numpy as np
from sentence_transformers import SentenceTransformer

# Ensure project root is importable
if os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from ai_core.features.fluency_features import extract_fluency_features
from ai_core.evaluation.relevance import compute_relevance
from ai_core.evaluation.clarity import compute_grammar_score, compute_lexical_metrics
from ai_core.evaluation.fluency import compute_filler_score  # ✅ NEW

# -------------------------
# Load Models
# -------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

clarity_model = joblib.load(os.path.join(BASE_DIR, "models", "clarity_model.pkl"))
fluency_model = joblib.load(os.path.join(BASE_DIR, "models", "fluency_model.pkl"))
fusion_model = joblib.load(os.path.join(BASE_DIR, "models", "fusion_model.pkl"))

sbert = SentenceTransformer("all-MiniLM-L6-v2")


def evaluate_answer(answer_text, audio, duration, question):

    # -------------------------
    # Basic features
    # -------------------------

    clean_text = answer_text.strip()
    word_count = len(clean_text.split())

    # 🔥 Fix: Short-circuit for empty / no speech
    if word_count < 2 or clean_text == "":
        print("\n[INFO] No significant speech detected. Returning 0.0 scores.\n")
        return 0.0, 0.0, 0.0, 0.0, 0.0

    wpm = (word_count / duration) * 60 if duration > 0 else 0
    volume = float(np.mean(np.abs(audio))) if audio is not None else 0.05

    # -------------------------
    # Communication models
    # -------------------------

    embedding = sbert.encode([answer_text])

    # 🔥 CLARITY (ML explicitly tracking deep Text Complexity and Grammar)
    clarity_grammar = compute_grammar_score(answer_text)
    ttr, asl, lexical_wc = compute_lexical_metrics(answer_text)
    
    # Inject all mathematical rules into the end of the SBERT matrix exactly as trained
    heuristic_array = np.array([clarity_grammar, ttr, asl, lexical_wc])
    clarity_features = np.concatenate([embedding[0], heuristic_array]).reshape(1, -1)
    
    # Advanced 388-dimension ML execution
    clarity_ml = clarity_model.predict(clarity_features)[0] * 5
    clarity = clarity_ml

    # 🔥 RELEVANCE (semantic)
    relevance = compute_relevance(question, answer_text)

    # 🔥 FLUENCY (ML + Filler)
    fluency_ml = fluency_model.predict([extract_fluency_features(answer_text)])[0] * 5
    fluency_filler = compute_filler_score(answer_text)
    fluency = (0.7 * fluency_ml) + (0.3 * fluency_filler)

    clarity = float(np.clip(clarity, 1, 5))
    fluency = float(np.clip(fluency, 1, 5))
    relevance = float(np.clip(relevance, 1, 5))

    # -------------------------
    # Confidence estimation
    # -------------------------

    # Baseline human gets the benefit of the doubt
    confidence = 3.5

    if volume < 0.01:
        confidence -= 2.0
    elif volume < 0.02:
        confidence -= 1.0
    elif volume > 0.06:   # Assertive/loud voice
        confidence += 0.5 
    else:                 # Normal conversational volume
        confidence += 0.2

    if wpm < 40:
        confidence -= 1.5   # Stalling
    elif wpm < 80:
        confidence -= 0.5   # Hesitant
    elif wpm > 170:
        confidence -= 1.0   # Nervous rambling, too fast
    elif wpm > 110:
        confidence += 0.8   # Strong, steady conversational pace
    else:                   # ~80-110 WPM (Average but safe)
        confidence += 0.2

    if word_count < 5:
        confidence -= 1.5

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
    
    # -------------------------
    # Hard Acoustic Guardrails
    # -------------------------
    # The XGBoost meta-model heavily favors text semantics. We apply a manual safety 
    # net to artificially slash final scores if the physical delivery is failing
    # (mumbling, stalling, extreme quiet).
    if volume < 0.015 or wpm < 30:
        final_score -= 1.8  # Aggressive penalty for inaudible or stalling speech
    elif volume < 0.025 or wpm < 55:
        final_score -= 0.8  # Moderate penalty for weak/slow speaking
        
    if word_count < 10:
        final_score -= 1.5  # Heavy penalty for short, one-sentence dodges

    final_score = float(np.clip(final_score, 1, 5))

    return clarity, fluency, relevance, confidence, final_score