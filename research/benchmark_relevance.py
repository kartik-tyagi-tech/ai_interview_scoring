import os
import sys
import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# Add project root to path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

# Import the exact algorithmic math function currently used in your live engine
from ai_core.evaluation.relevance import compute_relevance

print("Loading high-fidelity communication dataset...")
data_path = os.path.join(BASE_DIR, "data", "raw", "communication_dataset.csv")
df = pd.read_csv(data_path)

predictions = []
actuals = []

print(f"Benchmarking Cosine Similarity Algorithm across {len(df)} rows...")
for _, row in df.iterrows():
    # Pass the actual question and answer into the algorithm
    math_score = compute_relevance(row['question'], row['answer'])
    
    # Store the results
    predictions.append(math_score)
    actuals.append(float(row['relevance']))

# Evaluate how well the pure math compares to human-given scores
rmse = np.sqrt(mean_squared_error(actuals, predictions))
mae = mean_absolute_error(actuals, predictions)
r2 = r2_score(actuals, predictions)

print("\n-------------------------------------------------")
print("🎯 ALGORITHMIC RELEVANCE ACCURACY BENCHMARK 🎯")
print("-------------------------------------------------")
print("RMSE (Lower is better)        :", round(rmse, 3))
print("MAE  (Lower is better)        :", round(mae, 3))
print("Mean Algorithmic Score        :", round(float(np.mean(predictions)), 3))
print("Mean Actual Human Score       :", round(float(np.mean(actuals)), 3))
print("-------------------------------------------------\n")
