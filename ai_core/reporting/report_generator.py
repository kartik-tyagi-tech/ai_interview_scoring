import numpy as np

from ai_core.reporting.skill_gap_analyzer import classify_gap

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
        },
        "full_transcript_history": all_scores
    }

    return report