import numpy as np
from scipy.stats import ttest_rel

# Replace these with your actual CV results
fusion_scores = np.array([0.833, 0.814, 0.762, 0.851, 0.851])
baseline_scores = np.array([0.586, 0.571, 0.409, -0.202, 0.344])

# Paired t-test
t_stat, p_value = ttest_rel(fusion_scores, baseline_scores)

print("Paired t-test Results")
print("----------------------")
print("T-statistic:", round(t_stat, 4))
print("P-value:", round(p_value, 6))

if p_value < 0.05:
    print("Result: Statistically significant improvement (p < 0.05)")
else:
    print("Result: Not statistically significant")