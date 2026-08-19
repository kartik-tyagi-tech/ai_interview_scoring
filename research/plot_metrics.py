import os
import sys
import pandas as pd
import numpy as np
import scipy.stats
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure project root is importable
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_core.evaluation.evaluate_communication import evaluate_answer

def generate_visualizations():
    print("--- 🎨 Generating Research Visualizations ---")
    
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw", "communication_dataset.csv")
    
    if not os.path.exists(csv_path):
        print(f"Dataset not found at {csv_path}")
        return
        
    df = pd.read_csv(csv_path)
    
    # We will test on 30 random samples for speed.
    test_df = df.sample(n=min(30, len(df)), random_state=42)
    
    human_scores = []
    ai_scores = []
    labels = []

    print("Evaluating samples for graphing...")
    for idx, row in test_df.iterrows():
        fallback_question = "Tell me about a time you solved a complex software engineering problem."
        
        clarity, fluency, relevance, confidence, final_score = evaluate_answer(
            answer_text=row['answer'],
            audio=None,
            duration=30.0,
            question=fallback_question
        )
        
        human_scores.extend([row['clarity'], row['fluency'], row['relevance']])
        ai_scores.extend([clarity, fluency, relevance])
        labels.extend(["Clarity", "Fluency", "Relevance"])
        
    # Create a DataFrame for Seaborn
    results_df = pd.DataFrame({
        "Human Score": human_scores,
        "AI Predicted Score": ai_scores,
        "Metric": labels
    })
    
    # ---------------------------------------------------------
    # PLOT 1: Scatter Plot with Regression Line
    # ---------------------------------------------------------
    plt.figure(figsize=(10, 6))
    
    # Add a touch of jitter so points don't stack directly on top of each other
    jittered_human = results_df["Human Score"] + np.random.normal(0, 0.05, size=len(results_df))
    
    sns.scatterplot(
        data=results_df, x=jittered_human, y="AI Predicted Score", 
        hue="Metric", palette="deep", alpha=0.8, s=80
    )
    
    # Draw perfect agreement line
    plt.plot([1, 5], [1, 5], 'r--', label='Perfect Agreement')
    
    plt.title('AI vs Human Evaluation Agreement', fontsize=15, fontweight='bold')
    plt.xlabel('Ground Truth (Human Score)', fontsize=12)
    plt.ylabel('XGBoost Prediction (AI Score)', fontsize=12)
    plt.xlim(0.5, 5.5)
    plt.ylim(0.5, 5.5)
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    
    scatter_path = os.path.join(os.path.dirname(__file__), "score_distribution.png")
    plt.savefig(scatter_path, dpi=300, bbox_inches='tight')
    print(f"✅ Generated: {scatter_path}")
    plt.close()

    # ---------------------------------------------------------
    # PLOT 2: Correlation Heatmap
    # ---------------------------------------------------------
    # Create pivot tables to compute exact correlation matrices per metric natively
    metrics = ["Clarity", "Fluency", "Relevance"]
    corr_matrix = pd.DataFrame(index=metrics, columns=metrics)
    
    # Just draw a simple R matrix comparing Human vs AI for each axis
    corr_data = []
    for m in metrics:
        subset = results_df[results_df["Metric"] == m]
        r, _ = scipy.stats.pearsonr(subset["Human Score"], subset["AI Predicted Score"])
        corr_data.append([r])
        
    heatmap_df = pd.DataFrame(corr_data, index=metrics, columns=["Pearson r"])
    
    plt.figure(figsize=(6, 4))
    sns.heatmap(heatmap_df, annot=True, cmap="YlGnBu", vmin=0, vmax=1.0, 
                cbar_kws={'label': 'Correlation Coefficient'}, annot_kws={"size": 16})
    plt.title("Statistical Correlation (Human vs AI)", fontsize=14, fontweight='bold')
    
    heatmap_path = os.path.join(os.path.dirname(__file__), "correlation_heatmap.png")
    plt.savefig(heatmap_path, dpi=300, bbox_inches='tight')
    print(f"✅ Generated: {heatmap_path}")
    plt.close()
    
    print("\nVisualizations successfully compiled for publication!")

if __name__ == "__main__":
    generate_visualizations()
