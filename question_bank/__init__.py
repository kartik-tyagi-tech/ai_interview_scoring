import os
import sys

# Ensure project root is importable when running this file directly.
if os.path.dirname(os.path.dirname(os.path.abspath(__file__))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from question_bank.questions_dsa import QUESTION_BANK_DSA
import random

def get_question(domain, difficulty):
    if domain == "DSA":
        questions = QUESTION_BANK_DSA[difficulty]
        return random.choice(questions)

    raise ValueError("Unknown domain")