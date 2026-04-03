import os
import sys
import numpy as np

# Ensure project root is importable when running this file directly.
if os.path.dirname(os.path.dirname(os.path.abspath(__file__))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reporting.skill_gap_analyzer import classify_gap

def generate_final_report(all_scores):

    clarity_avg = np.mean([s["clarity"] for s in all_scores])
    fluency_avg = np.mean([s["fluency"] for s in all_scores])
    relevance_avg = np.mean([s["relevance"] for s in all_scores])
    confidence_avg = np.mean([s["confidence"] for s in all_scores])

    overall = (
        0.35 * relevance_avg +
        0.30 * clarity_avg +
        0.20 * fluency_avg +
        0.15 * confidence_avg
    )

    report = {
        "average_clarity": round(float(clarity_avg), 2),
        "average_fluency": round(float(fluency_avg), 2),
        "average_relevance": round(float(relevance_avg), 2),
        "average_confidence": round(float(confidence_avg), 2),
        "overall_score": round(float(overall), 2),
        "skill_gap": {
            "clarity": classify_gap(clarity_avg, "clarity"),
            "fluency": classify_gap(fluency_avg, "fluency"),
            "relevance": classify_gap(relevance_avg, "relevance"),
            "confidence": classify_gap(confidence_avg, "confidence")
        }
    }

    return report