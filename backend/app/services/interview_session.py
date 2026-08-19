from ai_core.question_bank import get_question
from ai_core.evaluation.evaluate_communication import evaluate_answer
from ai_core.reporting.report_generator import generate_final_report
from config.settings import HARD_THRESHOLD, MEDIUM_THRESHOLD


class InterviewSession:
    def __init__(self, domain="dsa"):
        self.domain = domain
        self.current_difficulty = "medium"
        self.all_scores = []
        self.recent_scores = []  # rolling window of last 3 final scores
        self.asked_questions = set()
        self.question_count = 0
        self.max_questions = 5
        self.last_question = None

    def get_next_question(self):
        if self.question_count >= self.max_questions:
            return None

        question = get_question(self.domain, self.current_difficulty)

        while question in self.asked_questions:
            question = get_question(self.domain, self.current_difficulty)

        self.asked_questions.add(question)
        self.question_count += 1
        self.last_question = question

        return {
            "text": question,
            "difficulty": self.current_difficulty
        }

    def evaluate(self, answer_text, audio, duration, archive_wav):
        clarity, fluency, relevance, confidence, final_score = evaluate_answer(
            answer_text,
            audio,
            duration,
            self.last_question
        )

        # Store all scores AND the actual transcript linking back to the audio file
        self.all_scores.append({
            "question": self.last_question,
            "transcript": answer_text,
            "audio_filepath": archive_wav,
            "clarity": clarity,
            "fluency": fluency,
            "relevance": relevance,
            "confidence": confidence,
            "final_score": final_score
        })

        # Adaptive difficulty: rolling window of last 3 scores
        self.recent_scores.append(final_score)
        if len(self.recent_scores) > 3:
            self.recent_scores.pop(0)

        avg_recent = sum(self.recent_scores) / len(self.recent_scores)

        if avg_recent >= HARD_THRESHOLD:
            self.current_difficulty = "hard"
        elif avg_recent >= MEDIUM_THRESHOLD:
            self.current_difficulty = "medium"
        else:
            self.current_difficulty = "easy"

        return clarity, fluency, relevance, confidence, final_score

    def generate_report(self):
        return generate_final_report(self.all_scores)
