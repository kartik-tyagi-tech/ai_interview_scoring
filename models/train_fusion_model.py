import os
import joblib
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split, KFold, cross_val_score
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from xgboost import XGBRegressor

# -------------------------
# Load Dataset
# -------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dataset_path = os.path.join(BASE_DIR, "data", "processed", "fusion_dataset.csv")

df = pd.read_csv(dataset_path)

X = df.drop("final_score", axis=1)
y = df["final_score"]

# -------------------------
# Model Definition
# -------------------------

model = XGBRegressor(
    n_estimators=200,
    max_depth=4,
    learning_rate=0.05,
    random_state=42
)

# -------------------------
# Cross Validation (5-Fold)
# -------------------------

kf = KFold(n_splits=5, shuffle=True, random_state=42)

r2_scores = cross_val_score(model, X, y, cv=kf, scoring="r2")
neg_mse_scores = cross_val_score(model, X, y, cv=kf, scoring="neg_mean_squared_error")

rmse_scores = np.sqrt(-neg_mse_scores)

print("\nCross-Validation Results (5-Fold)")
print("----------------------------------")
print("R2 Scores:", np.round(r2_scores, 3))
print("Mean R2:", round(np.mean(r2_scores), 3))
print("Mean RMSE:", round(np.mean(rmse_scores), 3))

# -------------------------
# Final Train-Test Split (for reporting)
# -------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)
mae = mean_absolute_error(y_test, y_pred)

print("\nFinal Test Set Performance")
print("---------------------------")
print("RMSE :", round(rmse, 3))
print("MAE  :", round(mae, 3))
print("R2   :", round(r2, 3))

# -------------------------
# Save Model
# -------------------------

model_path = os.path.join(BASE_DIR, "models", "fusion_model.pkl")
joblib.dump(model, model_path)

print("\nFusion model saved at:", model_path)