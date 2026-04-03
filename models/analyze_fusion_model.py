import os
import joblib
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------
# Load Model
# -------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(BASE_DIR, "models", "fusion_model.pkl")

model = joblib.load(model_path)

# Feature names must match training dataset
feature_names = [
    "Clarity",
    "Fluency",
    "Relevance",
    "Confidence",
    "WPM",
    "Volume",
    "Word_Count"
]

# -------------------------
# Extract Feature Importance
# -------------------------

importances = model.feature_importances_

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importances
}).sort_values(by="Importance", ascending=False)

print("\nFusion Model Feature Importance")
print("--------------------------------")
print(importance_df)

# -------------------------
# Plot
# -------------------------

plt.figure()
plt.bar(importance_df["Feature"], importance_df["Importance"])
plt.xticks(rotation=45)
plt.title("Fusion Model Feature Importance")
plt.xlabel("Feature")
plt.ylabel("Importance Score")
plt.tight_layout()
plt.show()