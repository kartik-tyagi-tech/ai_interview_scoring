import os
import pandas as pd
import numpy as np
import joblib
from sentence_transformers import SentenceTransformer
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sys
sys.path.append(BASE_DIR)

from ai_core.evaluation.clarity import compute_grammar_score, compute_lexical_metrics

df = pd.read_csv(os.path.join(BASE_DIR, "data", "raw", "communication_dataset.csv"))

text_col = "answer" if "answer" in df.columns else "answer_text"
X_text = df[text_col].tolist()
y = df["clarity"].values / 5.0

sbert = SentenceTransformer("all-MiniLM-L6-v2")
X_embeds = sbert.encode(X_text, show_progress_bar=True)

print("Calculating Heuristics...")
grammar_scores = []
ttr_scores = []
asl_scores = []
word_counts = []

for text in X_text:
    grammar_scores.append(compute_grammar_score(text))
    ttr, asl, wc = compute_lexical_metrics(text)
    ttr_scores.append(ttr)
    asl_scores.append(asl)
    word_counts.append(wc)

heuristics = np.column_stack((
    grammar_scores,
    ttr_scores,
    asl_scores,
    word_counts
))

# Fuse SBERT Context + Explicit Lexical Complexities into the brain
X = np.hstack([X_embeds, heuristics])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# High Level XGBoost Model configuration for combinatorial lexical understanding
model = XGBRegressor(
    n_estimators=500,
    learning_rate=0.03,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="reg:squarederror",
    random_state=42
)

model.fit(X_train, y_train)

preds = model.predict(X_test)
rmse = np.sqrt(mean_squared_error(y_test * 5, preds * 5))
print("Clarity RMSE:", round(rmse, 3))

joblib.dump(model, os.path.join(BASE_DIR, "models", "clarity_model.pkl"))
