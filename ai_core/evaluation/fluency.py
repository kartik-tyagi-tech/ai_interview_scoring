FILLERS = ["um", "uh", "like", "you know", "basically", "actually"]

def compute_filler_score(text):
    if not text.strip():
        return 0.0

    words = text.lower().split()
    total_words = len(words)

    if total_words == 0:
        return 0.0

    filler_count = sum(words.count(f) for f in FILLERS)

    filler_ratio = filler_count / total_words

    # Convert to 1–5 scale (less filler = better)
    score = max(0, 5 * (1 - filler_ratio))

    return float(score)