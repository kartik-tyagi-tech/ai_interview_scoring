import os
import joblib
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score


# -----------------------------
# Load Dataset
# -----------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
data_path = os.path.join(BASE_DIR, "data", "raw", "communication_dataset.csv")

df = pd.read_csv(data_path)

# -----------------------------
# TEXT-ONLY FEATURES
# -----------------------------

X = df[["clarity", "fluency", "relevance"]]
y = df["final_score"]

# -----------------------------
# Train-Test Split
# -----------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# -----------------------------
# Train Model
# -----------------------------

model = RandomForestRegressor(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

# -----------------------------
# Cross Validation
# -----------------------------

cv_r2 = cross_val_score(model, X, y, cv=5, scoring="r2")
cv_rmse = -cross_val_score(model, X, y, cv=5,
                           scoring="neg_root_mean_squared_error")

print("\nText-Only Baseline Cross-Validation")
print("------------------------------------")
print("R2 Scores:", np.round(cv_r2, 3))
print("Mean R2:", round(cv_r2.mean(), 3))
print("Mean RMSE:", round(cv_rmse.mean(), 3))

# -----------------------------
# Test Performance
# -----------------------------

y_pred = model.predict(X_test)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print("\nText-Only Final Test Performance")
print("----------------------------------")
print("RMSE :", round(rmse, 3))
print("MAE  :", round(mae, 3))
print("R2   :", round(r2, 3))

# -----------------------------
# Save Model
# -----------------------------

model_path = os.path.join(BASE_DIR, "models", "text_baseline_model.pkl")
joblib.dump(model, model_path)

print("\nText baseline model saved at:", model_path)