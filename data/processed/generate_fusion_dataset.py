import numpy as np
import pandas as pd
import os

np.random.seed(42)

rows = []

for _ in range(150):

    # Simulate feature ranges
    clarity = np.random.uniform(1, 5)
    fluency = np.random.uniform(1, 5)
    relevance = np.random.uniform(1, 5)
    confidence = np.random.uniform(1, 5)

    word_count = np.random.randint(1, 60)
    wpm = np.random.uniform(20, 190)
    volume = np.random.uniform(0.005, 0.09)

    # Simulated human-like final score logic
    base_score = (
        0.35 * relevance +
        0.30 * clarity +
        0.20 * fluency +
        0.15 * confidence
    )

    # Behavioral penalties
    if word_count < 5:
        base_score -= 0.8

    if wpm < 40:
        base_score -= 0.5
    elif 80 <= wpm <= 150:
        base_score += 0.3

    if volume < 0.015:
        base_score -= 0.6

    final_score = np.clip(base_score, 1, 5)

    rows.append([
        clarity,
        fluency,
        relevance,
        confidence,
        wpm,
        volume,
        word_count,
        final_score
    ])

df = pd.DataFrame(rows, columns=[
    "clarity",
    "fluency",
    "relevance",
    "confidence",
    "wpm",
    "volume",
    "word_count",
    "final_score"
])

import os

# Get absolute path of current file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

output_path = os.path.join(BASE_DIR, "processed", "fusion_dataset.csv")

df.to_csv(output_path, index=False)

print("Synthetic fusion dataset generated successfully.")
print("Saved at:", output_path)