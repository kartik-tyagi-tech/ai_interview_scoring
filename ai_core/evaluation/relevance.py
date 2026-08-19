import numpy as np
from sentence_transformers.cross_encoder import CrossEncoder

# Instantiate semantic deep-learning Cross-Encoder natively
cross_encoder = CrossEncoder('cross-encoder/stsb-distilroberta-base')

def compute_relevance(question, answer):
    if not isinstance(question, str) or not isinstance(answer, str):
        return 0.0

    if not question.strip() or not answer.strip():
        return 0.0

    # Cross-Encoder strictly forces the transformer to natively process both the 
    # question and answer interactively, yielding an insanely accurate output (0.0 to 1.0)
    score = cross_encoder.predict([(question, answer)])[0]

    # STSB outputs are functionally native ratios, simply scale to your 1-5 API parameter
    # e.g., if STS score is 0.8, (0.8 * 4.0) + 1.0 = 4.2
    final_score = float((score * 4.0) + 1.0)  

    return float(np.clip(final_score, 1.0, 5.0))