from config.settings import HARD_THRESHOLD, MEDIUM_THRESHOLD


def determine_next_difficulty(overall_score):
    if overall_score >= HARD_THRESHOLD:
        return "hard"
    elif overall_score >= MEDIUM_THRESHOLD:
        return "medium"
    else:
        return "easy"