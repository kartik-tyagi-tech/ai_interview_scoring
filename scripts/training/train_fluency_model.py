import os
import sys
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ai_core.features.fluency_features import extract_fluency_features

df = pd.read_csv(os.path.join(BASE_DIR, "data", "raw", "communication_dataset.csv"))

text_col = "answer" if "answer" in df.columns else "answer_text"
X = df[text_col].apply(extract_fluency_features).tolist()
y = df["fluency"].values / 5.0

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = XGBRegressor(
    n_estimators=200,
    learning_rate=0.05,
    max_depth=4,
    objective="reg:squarederror",
    random_state=42
)

model.fit(X_train, y_train)

preds = model.predict(X_test)
rmse = np.sqrt(mean_squared_error(y_test * 5, preds * 5))
print("Fluency RMSE:", round(rmse, 3))

joblib.dump(model, os.path.join(BASE_DIR, "models", "fluency_model.pkl"))
