import os
import sys

# Ensure project root is importable when running this file directly.
if os.path.dirname(os.path.dirname(os.path.abspath(__file__))) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import HARD_THRESHOLD, MEDIUM_THRESHOLD


def determine_next_difficulty(overall_score):
    if overall_score >= HARD_THRESHOLD:
        return "hard"
    elif overall_score >= MEDIUM_THRESHOLD:
        return "medium"
    else:
        return "easy"