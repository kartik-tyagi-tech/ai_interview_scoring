import os
import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data_path = os.path.join(BASE_DIR, "data", "processed", "fusion_dataset.csv")

df = pd.read_csv(data_path)

y = df["final_score"]

def evaluate_model(feature_list, label):
    X = df[feature_list]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=200,
        random_state=42
    )

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    r2 = r2_score(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    print(f"\n{label}")
    print("-" * 30)
    print("R2   :", round(r2, 3))
    print("RMSE :", round(rmse, 3))

# ---------------------------
# FULL FUSION
# ---------------------------

evaluate_model(
    ["clarity", "fluency", "relevance", "confidence", "volume", "wpm", "word_count"],
    "Full Fusion Model"
)

# ---------------------------
# WITHOUT ACOUSTIC FEATURES
# ---------------------------

evaluate_model(
    ["clarity", "fluency", "relevance", "confidence", "word_count"],
    "Without Acoustic (No Volume, No WPM)"
)

# ---------------------------
# WITHOUT CONFIDENCE
# ---------------------------

evaluate_model(
    ["clarity", "fluency", "relevance", "volume", "wpm", "word_count"],
    "Without Confidence"
)

# ---------------------------
# WITHOUT TEXT SEMANTICS
# ---------------------------

evaluate_model(
    ["fluency", "confidence", "volume", "wpm", "word_count"],
    "Without Clarity & Relevance"
)