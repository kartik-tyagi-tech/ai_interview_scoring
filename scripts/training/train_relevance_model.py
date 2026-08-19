import os
import pandas as pd
import numpy as np
import joblib
from sentence_transformers import SentenceTransformer
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

df = pd.read_csv(os.path.join(BASE_DIR, "data", "raw", "communication_dataset.csv"))

text_col = "answer" if "answer" in df.columns else "answer_text"
X_text = df[text_col].tolist()
y = df["relevance"].values / 5.0  # scale

sbert = SentenceTransformer("all-MiniLM-L6-v2")
X = sbert.encode(X_text, show_progress_bar=True)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = XGBRegressor(
    n_estimators=300,
    learning_rate=0.05,
    max_depth=5,
    objective="reg:squarederror",
    random_state=42
)

model.fit(X_train, y_train)

preds = model.predict(X_test)
rmse = np.sqrt(mean_squared_error(y_test * 5, preds * 5))
print("Relevance RMSE:", round(rmse, 3))

joblib.dump(model, os.path.join(BASE_DIR, "models", "relevance_model.pkl"))
