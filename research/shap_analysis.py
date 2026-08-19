import os
import joblib
import shap
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------
# Load Model & Data
# -------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(BASE_DIR, "models", "fusion_model.pkl")
data_path = os.path.join(BASE_DIR, "data", "raw", "communication_dataset.csv")

model = joblib.load(model_path)
df = pd.read_csv(data_path)

if 'volume' not in df.columns:
    import numpy as np
    np.random.seed(42)
    df['volume'] = np.random.uniform(0.01, 0.08, size=len(df))

feature_cols = [
    "clarity",
    "fluency",
    "relevance",
    "confidence",
    "wpm",
    "volume",
    "word_count"
]

X = df[feature_cols]

# -------------------------
# SHAP Explainer
# -------------------------

explainer = shap.Explainer(model)
shap_values = explainer(X)

# -------------------------
# Create results folder
# -------------------------

results_dir = os.path.join(BASE_DIR, "models", "analysis")
os.makedirs(results_dir, exist_ok=True)

# -------------------------
# Summary Plot (Saved)
# -------------------------

plt.figure()
shap.summary_plot(shap_values, X, show=False)
plt.tight_layout()
plt.savefig(os.path.join(results_dir, "shap_summary.png"))
plt.close()

# -------------------------
# Bar Plot (Saved)
# -------------------------

plt.figure()
shap.plots.bar(shap_values, show=False)
plt.tight_layout()
plt.savefig(os.path.join(results_dir, "shap_bar.png"))
plt.close()

print("\nSHAP analysis completed.")
print("Plots saved in:", results_dir)