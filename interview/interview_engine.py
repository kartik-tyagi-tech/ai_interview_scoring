import os
import sys
import json
import datetime
import time

# Ensure project root is importable when running this file directly.
if os.path.dirname(os.path.dirname(os.path.abspath(__file__))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from question_bank import get_question
from interview.adaptive_logic import determine_next_difficulty
from reporting.report_generator import generate_final_report
from evaluation.evaluate_communication import evaluate_answer

from asr.voice_interface import record_audio, transcribe_audio, speak


def run_interview():

    domain = "DSA"
    current_difficulty = "medium"
    all_scores = []
    asked_questions = set()

    print("\n--- AI Interview Started ---\n")

    for i in range(5):

        question = get_question(domain, current_difficulty)

        while question in asked_questions:
            question = get_question(domain, current_difficulty)

        asked_questions.add(question)

        print(f"\nQuestion {i+1} ({current_difficulty}): {question}")

        speak(question)
        time.sleep(1)

        print("Recording your answer...")
        audio, sr = record_audio(duration=12)
        answer = transcribe_audio(audio, sr)

        print("Transcribed Answer:", answer)

        # -------------------------
        # Evaluation
        # -------------------------

        if answer.strip() == "":
            clarity = 1.0
            fluency = 1.0
            relevance = 1.0
            confidence = 1.0
            final_score = 1.0
        else:
            clarity, fluency, relevance, confidence, final_score = evaluate_answer(
                answer, audio, 12
            )

        # Always append (even empty answers)
        all_scores.append({
            "question": question,
            "clarity": clarity,
            "fluency": fluency,
            "relevance": relevance,
            "confidence": confidence,
            "final_score": final_score
        })

        # Adaptive difficulty uses learned fusion score
        current_difficulty = determine_next_difficulty(final_score)

        print("-" * 50)

    generate_final_report(all_scores)
    save_session(all_scores)


def save_session(all_scores):

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sessions_dir = os.path.join(BASE_DIR, "data", "sessions")
    os.makedirs(sessions_dir, exist_ok=True)

    avg_clarity = sum(s["clarity"] for s in all_scores) / len(all_scores)
    avg_fluency = sum(s["fluency"] for s in all_scores) / len(all_scores)
    avg_relevance = sum(s["relevance"] for s in all_scores) / len(all_scores)
    avg_confidence = sum(s["confidence"] for s in all_scores) / len(all_scores)
    avg_final = sum(s["final_score"] for s in all_scores) / len(all_scores)

    session_data = {
        "date": str(datetime.datetime.now()),
        "average_clarity": round(avg_clarity, 2),
        "average_fluency": round(avg_fluency, 2),
        "average_relevance": round(avg_relevance, 2),
        "average_confidence": round(avg_confidence, 2),
        "final_interview_score": round(avg_final, 2),
        "details": all_scores
    }

    filename = os.path.join(
        sessions_dir,
        f"session_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )

    with open(filename, "w") as f:
        json.dump(session_data, f, indent=4)

    print("\nSession saved to:", filename)


if __name__ == "__main__":
    run_interview()