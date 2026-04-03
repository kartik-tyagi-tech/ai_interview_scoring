import joblib
import numpy as np
from sentence_transformers import SentenceTransformer
from scipy.special import expit
from features.fluency_features import extract_fluency_features

clarity_model = joblib.load("clarity_model.pkl")
relevance_model = joblib.load("relevance_model.pkl")
fluency_model = joblib.load("fluency_model.pkl")

sbert = SentenceTransformer("all-MiniLM-L6-v2")

answer = input("Enter interview answer:\n")

embedding = sbert.encode([answer])
clarity = expit(clarity_model.predict(embedding))[0] * 5
relevance = expit(relevance_model.predict(embedding))[0] * 5

fluency_features = [extract_fluency_features(answer)]
fluency = expit(fluency_model.predict(fluency_features))[0] * 5

print("\nPredicted Communication Scores:")
print("Clarity   :", round(clarity, 2))
print("Fluency   :", round(fluency, 2))
print("Relevance :", round(relevance, 2))

