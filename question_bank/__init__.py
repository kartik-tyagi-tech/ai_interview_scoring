from question_bank.questions_dsa import QUESTION_BANK_DSA
import random

def get_question(domain, difficulty):
    if domain == "DSA":
        questions = QUESTION_BANK_DSA[difficulty]
        return random.choice(questions)

    raise ValueError("Unknown domain")