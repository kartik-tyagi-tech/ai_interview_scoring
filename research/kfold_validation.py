import os
import sys
import pandas as pd
import numpy as np
from sklearn.model_selection import KFold
from xgboost import XGBRegressor
from sentence_transformers import SentenceTransformer
from sklearn.metrics import mean_absolute_error, r2_score

# Ensure project root is importable
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_core.features.fluency_features import extract_fluency_features

def validate_kfold():
    print("--- 🧠 Running 5-Fold Cross Validation Robustness Test ---")
    
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw", "communication_dataset.csv")
    if not os.path.exists(csv_path):
        print(f"Dataset not found at {csv_path}")
        return
        
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} samples for K-Fold evaluation.\n")
    
    # 1. Prepare Text Embeddings
    print("Vectorizing transcripts with SBERT (this may take a moment)...")
    sbert = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = sbert.encode(df['answer'].tolist())
    
    # Extract traditional NLP features
    print("Extracting lexical features...")
    fluency_feats = np.array([extract_fluency_features(text) for text in df['answer']])
    
    # ---------------------------------------------------------
    # Test Clarity Engine
    # ---------------------------------------------------------
    X_clarity = embeddings
    y_clarity = df['clarity'].values
    
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    print("\n--- 🧊 CLARITY MODEL VALIDATION ---")
    r2_scores = []
    mae_scores = []
    
    fold = 1
    for train_index, test_index in kf.split(X_clarity):
        X_train, X_test = X_clarity[train_index], X_clarity[test_index]
        y_train, y_test = y_clarity[train_index], y_clarity[test_index]
        
        # Initialize an isolated fresh model to prevent memory leaks across folds
        model = XGBRegressor(n_estimators=100, max_depth=3, learning_rate=0.1, random_state=42)
        model.fit(X_train, y_train)
        
        preds = model.predict(X_test)
        
        r2 = r2_score(y_test, preds)
        mae = mean_absolute_error(y_test, preds)
        
        r2_scores.append(r2)
        mae_scores.append(mae)
        print(f"Fold {fold} | R² = {r2:.3f} | MAE = {mae:.3f}")
        fold += 1
        
    print(f">> CLARITY AVERAGES  | R² = {np.mean(r2_scores):.3f} (±{np.std(r2_scores):.3f}) | MAE = {np.mean(mae_scores):.3f}")

    # ---------------------------------------------------------
    # Test Fluency Engine
    # ---------------------------------------------------------
    X_fluency = fluency_feats
    y_fluency = df['fluency'].values
    
    print("\n--- 🌊 FLUENCY MODEL VALIDATION ---")
    f_r2_scores = []
    f_mae_scores = []
    
    fold = 1
    for train_index, test_index in kf.split(X_fluency):
        X_train, X_test = X_fluency[train_index], X_fluency[test_index]
        y_train, y_test = y_fluency[train_index], y_fluency[test_index]
        
        # XGBoost handles fluency
        model = XGBRegressor(n_estimators=100, max_depth=3, learning_rate=0.1, random_state=42)
        model.fit(X_train, y_train)
        
        preds = model.predict(X_test)
        
        f_r2 = r2_score(y_test, preds)
        f_mae = mean_absolute_error(y_test, preds)
        
        f_r2_scores.append(f_r2)
        f_mae_scores.append(f_mae)
        print(f"Fold {fold} | R² = {f_r2:.3f} | MAE = {f_mae:.3f}")
        fold += 1
        
    print(f">> FLUENCY AVERAGES  | R² = {np.mean(f_r2_scores):.3f} (±{np.std(f_r2_scores):.3f}) | MAE = {np.mean(f_mae_scores):.3f}")
    
    print("\n✅ K-Fold validation successfully complete. Low variance indicates model robustness!")

if __name__ == "__main__":
    validate_kfold()
