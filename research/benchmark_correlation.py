import os
import sys
import pandas as pd
import numpy as np
import scipy.stats

# Ensure project root is importable
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_core.evaluation.evaluate_communication import evaluate_answer

def test_correlation():
    print("--- Starting AI Research Validation Benchmark ---")
    
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw", "communication_dataset.csv")
    
    if not os.path.exists(csv_path):
        print(f"Dataset not found at {csv_path}")
        return
        
    df = pd.read_csv(csv_path)
    print(f"Loaded dataset: {len(df)} samples")
    
    # We will test on 30 random samples for speed. Change this for final research paper.
    test_df = df.sample(n=min(30, len(df)), random_state=42)
    
    true_clarity = []
    pred_clarity = []
    
    true_fluency = []
    pred_fluency = []
    
    true_relevance = []
    pred_relevance = []

    print("\nEvaluating samples...")
    for idx, row in test_df.iterrows():
        # Fallback question for relevance calculation since dataset might not have a specific 'Question' column
        fallback_question = "Tell me about a time you solved a complex software engineering problem."
        
        clarity, fluency, relevance, confidence, final_score = evaluate_answer(
            answer_text=row['answer'],
            audio=None,
            duration=30.0,
            question=fallback_question
        )
        
        true_clarity.append(row['clarity'])
        pred_clarity.append(clarity)
        
        true_fluency.append(row['fluency'])
        pred_fluency.append(fluency)
        
        true_relevance.append(row['relevance'])
        pred_relevance.append(relevance)
        
    print("\n--- VALIDATION RESULTS ---")
    
    # Pearson R measures linear correlation (-1.0 to 1.0)
    # Target value for "human-level agreement" in research is typically > 0.65
    
    c_r, c_p = scipy.stats.pearsonr(true_clarity, pred_clarity)
    f_r, f_p = scipy.stats.pearsonr(true_fluency, pred_fluency)
    r_r, r_p = scipy.stats.pearsonr(true_relevance, pred_relevance)
    
    print(f"Clarity Correlation (Pearson r)   : {c_r:.3f} (p={c_p:.3e})")
    print(f"Fluency Correlation (Pearson r)   : {f_r:.3f} (p={f_p:.3e})")
    print(f"Relevance Correlation (Pearson r) : {r_r:.3f} (p={r_p:.3e})")
    print("-" * 30)
    
    overall_r = np.mean([c_r, f_r, r_r])
    print(f"Overall Model Agreement           : {overall_r:.3f}")
    
    if overall_r > 0.70:
        print("\nSTATUS: PUBLICATION READY (Strong Correlation)")
    elif overall_r > 0.50:
        print("\nSTATUS: MODERATE (Acceptable, but can be improved)")
    else:
        print("\nSTATUS: WEAK CORRELATION (Model is diverging from human labels)")

if __name__ == "__main__":
    test_correlation()
