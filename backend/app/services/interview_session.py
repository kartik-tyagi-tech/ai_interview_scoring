import os
import sys

# Ensure project root is importable when running this file directly.
if os.path.dirname(os.path.dirname(os.path.abspath(__file__))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from question_bank import get_question
from interview.adaptive_logic import determine_next_difficulty
from evaluation.evaluate_communication import evaluate_answer
from reporting.report_generator import generate_final_report

class InterviewSession:
    def __init__(self):
        self.domain = "DSA"
        self.current_difficulty = "medium"
        self.all_scores = []
        self.asked_questions = set()
        self.question_count = 0
        self.max_questions = 5

    def get_next_question(self):
        if self.question_count >= self.max_questions:
            return None

        question = get_question(self.domain, self.current_difficulty)

        while question in self.asked_questions:
            question = get_question(self.domain, self.current_difficulty)

        self.asked_questions.add(question)
        self.question_count += 1

        return question

    def evaluate(self, answer_text, audio, duration):
        clarity, fluency, relevance, confidence, final_score = evaluate_answer(
            answer_text, audio, duration
        )

        self.all_scores.append({
            "clarity": clarity,
            "fluency": fluency,
            "relevance": relevance,
            "confidence": confidence,
            "final_score": final_score
        })

        # Adaptive difficulty
        self.current_difficulty = determine_next_difficulty(final_score)

        return clarity, fluency, relevance, confidence, final_score

    def generate_report(self):
        return generate_final_report(self.all_scores)