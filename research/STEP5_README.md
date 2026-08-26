# Step 5 — MIT training and evaluation

This step implements the locked architecture from Step 4. The original MIT dataset is read-only.

## Models

### Relevance

No supervised training is performed. The frozen `cross-encoder/ms-marco-MiniLM-L-6-v2` remains a deterministic zero-shot question/answer scorer. Its raw relevance logit is converted with a sigmoid to a `[0,1]` zero-shot relevance score. Because the 50-row temporary relevance file has no human scores, no relevance validation metric is reported.

### Clarity

`interview_transcripts_by_turkers.csv` is loaded as the audited headerless two-field file (`session_id`, `transcript`). The complete session transcript is preserved; no Q1-Q5 transcript alignment is reconstructed.

For each session:

1. Normalize whitespace.
2. Use actual `Interviewer:` / `Interviewee:` markers where present.
3. Split only at defensible speaker/sentence boundaries.
4. Encode each segment with frozen `sentence-transformers/all-MiniLM-L6-v2`.
5. Mean-pool the segment embeddings into one 384-dimensional session vector.
6. Add deterministic lexical/text-statistical features.
7. Fit PCA with 16 components **inside each training fold only**.
8. Fit conservative XGBoost regression against `StructuredAnswers`.

### Fluency

`prosodic_features.csv` is grouped into 138 sessions using `P#Q1-Q5` / `PP#Q1-Q5`. Every usable numeric feature is averaged over exactly five question rows. The fully missing `loudness` column is excluded, leaving 56 features. XGBoost predicts `NoFillers`.

### Confidence

The identical 56-dimensional interview-level prosodic vector is used. XGBoost predicts `Calm`. Facial and SmileData features are not included.

## Validation

- 5-fold `GroupKFold`.
- Group key: participant number, so `P1` and `PP1` remain in the same fold.
- Four folds hold out approximately 14 participants; one holds out approximately 13.
- Learned imputation, PCA, and model fitting occur only on each training fold.
- XGBoost configuration is fixed before evaluation:

```text
n_estimators=50
max_depth=2
learning_rate=0.05
subsample=0.8
colsample_bytree=0.8
random_state=42
```

No extensive hyperparameter search is performed.

Metrics written by the script:

- MAE
- RMSE
- R²
- Fold-level results
- Mean and standard deviation across folds
- Pooled out-of-fold metrics

Negative R² values are retained and reported; they are not clipped or hidden.

## Run

```bash
python research/step5_mit_training.py \
  --dataset-root /path/to/MIT_INTERVIEW_DATASET \
  --output-dir research/outputs/step5
```

Expected output files:

```text
research/outputs/step5/
  fold_results.csv
  summary_results.csv
  metadata.json
  clarity_model.joblib
  fluency_model.joblib
  confidence_model.joblib
```

The script does not modify files under the MIT dataset root.
