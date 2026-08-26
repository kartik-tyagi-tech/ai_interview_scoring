"""
Step 5 — MIT interview scoring training/evaluation pipeline.

Implements the locked Step 4 architecture without changing the MIT dataset:
- Clarity: full-session transcript -> frozen SBERT mean pooling + deterministic
  lexical/text statistics -> fold-fitted PCA(16) -> conservative XGBoost -> StructuredAnswers.
- Fluency: Q1-Q5 prosodic mean -> 56 usable numeric features -> conservative XGBoost -> NoFillers.
- Confidence: same 56 prosodic features -> conservative XGBoost -> Calm.
- Relevance is intentionally NOT trained here: its frozen Cross-Encoder inference
  remains zero-shot and functional-but-unvalidated until human relevance scores exist.

Evaluation is 5-fold GroupKFold by participant number, keeping PRE and POST for a
participant in the same fold. All learned preprocessing is fit inside each training fold.

The MIT dataset is read-only. Model/result artifacts are written to the requested
output directory only.

Usage:
    python research/step5_mit_training.py \
        --dataset-root /path/to/MIT_INTERVIEW_DATASET \
        --output-dir research/outputs/step5

Dependencies are already represented in backend/requirements.txt.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import warnings
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

import joblib
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from xgboost import XGBRegressor

warnings.filterwarnings("ignore")

SEED = 42
N_SPLITS = 5
SBERT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
PCA_COMPONENTS = 16
XGB_PARAMS = dict(
    n_estimators=50,
    max_depth=2,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="reg:squarederror",
    random_state=SEED,
)
FILLERS = {"um", "uh", "uhm", "er", "like"}


def participant_number(session_id: str) -> int:
    """Map P1 and PP1 to the same participant group 1."""
    m = re.match(r"^(?:PP|P)(\d+)$", str(session_id).strip(), flags=re.I)
    if not m:
        raise ValueError(f"Unparseable session ID: {session_id!r}")
    return int(m.group(1))


def load_labels(dataset_root: Path) -> pd.DataFrame:
    path = dataset_root / "Labels" / "turker_scores_full_interview.csv"
    df = pd.read_csv(path)
    if "Worker" not in df.columns or "Participant" not in df.columns:
        raise ValueError("Rating CSV must contain Worker and Participant columns")
    df = df[df["Worker"].astype(str).str.upper().eq("AGGR")].copy()
    if len(df) != 138:
        raise ValueError(f"Expected 138 AGGR rows, found {len(df)}")
    df["session_id"] = df["Participant"].astype(str).str.strip().str.upper()
    df["participant_num"] = df["session_id"].map(participant_number)
    required = ["StructuredAnswers", "NoFillers", "Calm"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing target columns: {missing}")
    return df[["session_id", "participant_num"] + required].copy()


def load_prosody(dataset_root: Path) -> Tuple[pd.DataFrame, List[str]]:
    path = dataset_root / "Prosody" / "prosodic_features.csv"
    df = pd.read_csv(path)
    id_col = "participant&question"
    if id_col not in df.columns:
        raise ValueError(f"Missing {id_col!r} in prosody CSV")

    # The architecture explicitly excludes the fully missing loudness column and
    # uses all remaining usable numeric prosodic measurements.
    feature_cols = [
        c for c in df.columns
        if c != id_col and pd.api.types.is_numeric_dtype(df[c]) and not df[c].isna().all()
    ]
    if len(feature_cols) != 56:
        raise ValueError(f"Expected 56 usable prosodic columns, found {len(feature_cols)}")

    df["session_id"] = df[id_col].astype(str).str.extract(r"^((?:PP|P)\d+)Q[1-5]$", expand=False)
    df["question_num"] = pd.to_numeric(
        df[id_col].astype(str).str.extract(r"Q([1-5])$", expand=False), errors="coerce"
    )
    if df["session_id"].isna().any() or df["question_num"].isna().any():
        raise ValueError("Prosody IDs must follow P#Q1-Q5 or PP#Q1-Q5")

    counts = df.groupby("session_id")["question_num"].nunique()
    if len(counts) != 138 or not (counts == 5).all():
        raise ValueError("Expected exactly five Q1-Q5 rows for each of 138 sessions")

    agg = df.groupby("session_id", sort=True)[feature_cols].mean().reset_index()
    if agg.shape[1] != 57 or len(agg) != 138:
        raise ValueError("Unexpected aggregated prosody shape")
    agg["participant_num"] = agg["session_id"].map(participant_number)
    return agg, feature_cols


def read_headerless_transcripts(dataset_root: Path) -> pd.DataFrame:
    """Load the audited headerless transcript file using the locked explicit schema."""
    path = dataset_root / "Labels" / "interview_transcripts_by_turkers.csv"
    # The audited file is effectively headerless. The first field is the session ID
    # and the remaining CSV content is the transcript text. python's CSV reader is
    # used through pandas with header=None so the first record is not discarded.
    df = pd.read_csv(path, header=None, names=["session_id", "transcript"], dtype=str)
    if len(df) != 138:
        raise ValueError(f"Expected 138 transcript records, found {len(df)}")
    df["session_id"] = df["session_id"].astype(str).str.strip().str.upper()
    df["transcript"] = df["transcript"].fillna("").astype(str)
    df["participant_num"] = df["session_id"].map(participant_number)
    if df["session_id"].duplicated().any():
        raise ValueError("Transcript session IDs must be unique")
    return df[["session_id", "participant_num", "transcript"]]


def normalize_text(text: str) -> str:
    text = re.sub(r"\s+", " ", str(text)).strip()
    return text


def segments(text: str) -> List[str]:
    """Create defensible sentence/speaker-utterance segments without Q1-Q5 reconstruction."""
    text = normalize_text(text)
    if not text:
        return []
    # Preserve actual speaker-marker boundaries when present, then split on sentence
    # punctuation. No question reconstruction is attempted.
    chunks = re.split(r"(?=(?:Interviewer|Interviewee)\s*:)", text, flags=re.I)
    out: List[str] = []
    for chunk in chunks:
        chunk = re.sub(r"^(?:Interviewer|Interviewee)\s*:\s*", "", chunk, flags=re.I).strip()
        if not chunk:
            continue
        for sent in re.split(r"(?<=[.!?])\s+", chunk):
            sent = sent.strip()
            if sent:
                out.append(sent)
    return out


def tokens(text: str) -> List[str]:
    return re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?|\d+(?:\.\d+)?", text.lower())


def lexical_features(text: str) -> Dict[str, float]:
    text = normalize_text(text)
    segs = segments(text)
    toks = tokens(text)
    alpha = [t for t in toks if re.fullmatch(r"[a-z]+(?:'[a-z]+)?", t)]
    sent_lengths = [len(tokens(s)) for s in segs]
    counts = Counter(toks)
    bigrams = list(zip(toks, toks[1:]))
    repeated_bigrams = sum(v - 1 for v in Counter(bigrams).values() if v > 1)
    duplicate_adjacent = sum(a == b for a, b in zip(toks, toks[1:]))

    interviewer = re.findall(r"Interviewer\s*:\s*(.*?)(?=\s+Interviewee\s*:|$)", text, flags=re.I)
    interviewee = re.findall(r"Interviewee\s*:\s*(.*?)(?=\s+Interviewer\s*:|$)", text, flags=re.I)
    interviewer_text = " ".join(interviewer)
    interviewee_text = " ".join(interviewee)

    filler_count = sum(counts[f] for f in FILLERS)
    short = [n <= 5 for n in sent_lengths]
    repeated_tokens = sum(v - 1 for v in counts.values() if v > 1)
    unique = len(counts)
    n = len(toks)
    hapax = sum(v == 1 for v in counts.values())

    def safe_mean(xs: Sequence[float]) -> float:
        return float(np.mean(xs)) if xs else 0.0

    def safe_std(xs: Sequence[float]) -> float:
        return float(np.std(xs)) if xs else 0.0

    return {
        "char_count": float(len(text)),
        "token_count": float(n),
        "alphabetic_token_count": float(len(alpha)),
        "nonempty_segment_count": float(len(segs)),
        "sentence_count": float(len(sent_lengths)),
        "mean_sentence_length": safe_mean(sent_lengths),
        "median_sentence_length": float(np.median(sent_lengths)) if sent_lengths else 0.0,
        "std_sentence_length": safe_std(sent_lengths),
        "min_sentence_length": float(min(sent_lengths)) if sent_lengths else 0.0,
        "max_sentence_length": float(max(sent_lengths)) if sent_lengths else 0.0,
        "proportion_short_sentences": float(np.mean(short)) if short else 0.0,
        "unique_token_count": float(unique),
        "type_token_ratio": float(unique / n) if n else 0.0,
        "hapax_like_count": float(hapax),
        "mean_token_length": safe_mean([len(t) for t in toks]),
        "std_token_length": safe_std([len(t) for t in toks]),
        "repeated_token_count": float(repeated_tokens),
        "repeated_token_proportion": float(repeated_tokens / n) if n else 0.0,
        "repeated_bigram_count": float(repeated_bigrams),
        "duplicate_adjacent_token_proportion": float(duplicate_adjacent / max(1, n - 1)),
        "filler_count": float(filler_count),
        "interviewer_segment_count": float(len(interviewer)),
        "interviewee_segment_count": float(len(interviewee)),
        "interviewee_to_interviewer_segment_ratio": float(len(interviewee) / max(1, len(interviewer))),
        "interviewee_text_length": float(len(interviewee_text)),
        "interviewer_text_length": float(len(interviewer_text)),
    }


def encode_transcripts(texts: Sequence[str]) -> np.ndarray:
    encoder = SentenceTransformer(SBERT_MODEL)
    all_vectors: List[np.ndarray] = []
    for text in texts:
        segs = segments(text)
        if not segs:
            all_vectors.append(np.full(384, np.nan, dtype=float))
            continue
        emb = encoder.encode(segs, show_progress_bar=False, convert_to_numpy=True)
        all_vectors.append(np.asarray(emb, dtype=float).mean(axis=0))
    return np.vstack(all_vectors)


def make_model() -> XGBRegressor:
    return XGBRegressor(**XGB_PARAMS)


def metrics(y_true: np.ndarray, pred: np.ndarray) -> Dict[str, float]:
    return {
        "mae": float(mean_absolute_error(y_true, pred)),
        "rmse": float(math.sqrt(mean_squared_error(y_true, pred))),
        "r2": float(r2_score(y_true, pred)),
    }


def evaluate_target(
    X: np.ndarray,
    y: np.ndarray,
    groups: np.ndarray,
    target_name: str,
    clarity_mode: bool = False,
) -> Tuple[pd.DataFrame, Dict[str, float]]:
    splitter = GroupKFold(n_splits=N_SPLITS)
    fold_rows = []
    all_true: List[float] = []
    all_pred: List[float] = []

    for fold, (train_idx, test_idx) in enumerate(splitter.split(X, y, groups), start=1):
        imputer = SimpleImputer(strategy="median")
        X_train = imputer.fit_transform(X[train_idx])
        X_test = imputer.transform(X[test_idx])

        pca = None
        if clarity_mode:
            pca = PCA(n_components=PCA_COMPONENTS, random_state=SEED)
            X_train_sbert = X_train[:, :384]
            X_test_sbert = X_test[:, :384]
            X_train_pca = pca.fit_transform(X_train_sbert)
            X_test_pca = pca.transform(X_test_sbert)
            X_train = np.hstack([X_train_pca, X_train[:, 384:]])
            X_test = np.hstack([X_test_pca, X_test[:, 384:]])

        model = make_model()
        model.fit(X_train, y[train_idx])
        pred = model.predict(X_test)
        fold_metric = metrics(y[test_idx], pred)
        fold_rows.append({"target": target_name, "fold": fold, **fold_metric,
                          "n_train": len(train_idx), "n_test": len(test_idx),
                          "n_train_participants": len(np.unique(groups[train_idx])),
                          "n_test_participants": len(np.unique(groups[test_idx]))})
        all_true.extend(y[test_idx].tolist())
        all_pred.extend(pred.tolist())

    fold_df = pd.DataFrame(fold_rows)
    pooled = metrics(np.asarray(all_true), np.asarray(all_pred))
    summary = {
        "target": target_name,
        "mean_mae": float(fold_df["mae"].mean()),
        "sd_mae": float(fold_df["mae"].std(ddof=0)),
        "mean_rmse": float(fold_df["rmse"].mean()),
        "sd_rmse": float(fold_df["rmse"].std(ddof=0)),
        "mean_r2": float(fold_df["r2"].mean()),
        "sd_r2": float(fold_df["r2"].std(ddof=0)),
        "pooled_mae": pooled["mae"],
        "pooled_rmse": pooled["rmse"],
        "pooled_r2": pooled["r2"],
    }
    return fold_df, summary


def fit_final_artifact(X: np.ndarray, y: np.ndarray, clarity_mode: bool, out_path: Path) -> None:
    imputer = SimpleImputer(strategy="median")
    X_imp = imputer.fit_transform(X)
    pca = None
    if clarity_mode:
        pca = PCA(n_components=PCA_COMPONENTS, random_state=SEED)
        X_imp = np.hstack([pca.fit_transform(X_imp[:, :384]), X_imp[:, 384:]])
    model = make_model()
    model.fit(X_imp, y)
    joblib.dump({"model": model, "imputer": imputer, "pca": pca,
                 "seed": SEED, "xgb_params": XGB_PARAMS}, out_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("research/outputs/step5"))
    args = parser.parse_args()
    root = args.dataset_root
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)

    labels = load_labels(root)
    prosody, prosody_cols = load_prosody(root)
    transcripts = read_headerless_transcripts(root)

    # Align only on verified session IDs. No target is used during feature creation.
    base = labels.merge(prosody, on=["session_id", "participant_num"], how="inner")
    if len(base) != 138:
        raise ValueError(f"Prosody/label alignment produced {len(base)} rows, expected 138")
    text_base = labels[["session_id", "participant_num", "StructuredAnswers"]].merge(
        transcripts, on=["session_id", "participant_num"], how="inner"
    )
    if len(text_base) != 138:
        raise ValueError(f"Transcript/label alignment produced {len(text_base)} rows, expected 138")

    # Clarity feature construction: frozen SBERT mean-pooled session vector + lexical stats.
    sbert = encode_transcripts(text_base["transcript"].tolist())
    lexical = pd.DataFrame([lexical_features(t) for t in text_base["transcript"]]).to_numpy(dtype=float)
    X_clarity = np.hstack([sbert, lexical])

    # Prosodic models: exactly the 56 feature columns, interview-level Q1-Q5 means.
    X_prosody = base[prosody_cols].to_numpy(dtype=float)
    groups = base["participant_num"].to_numpy()

    clarity_folds, clarity_summary = evaluate_target(
        X_clarity, text_base["StructuredAnswers"].to_numpy(dtype=float),
        text_base["participant_num"].to_numpy(), "StructuredAnswers", clarity_mode=True
    )
    fluency_folds, fluency_summary = evaluate_target(
        X_prosody, base["NoFillers"].to_numpy(dtype=float), groups, "NoFillers"
    )
    confidence_folds, confidence_summary = evaluate_target(
        X_prosody, base["Calm"].to_numpy(dtype=float), groups, "Calm"
    )

    folds = pd.concat([clarity_folds, fluency_folds, confidence_folds], ignore_index=True)
    summaries = pd.DataFrame([clarity_summary, fluency_summary, confidence_summary])
    folds.to_csv(out / "fold_results.csv", index=False)
    summaries.to_csv(out / "summary_results.csv", index=False)

    fit_final_artifact(X_clarity, text_base["StructuredAnswers"].to_numpy(dtype=float), True,
                       out / "clarity_model.joblib")
    fit_final_artifact(X_prosody, base["NoFillers"].to_numpy(dtype=float), False,
                       out / "fluency_model.joblib")
    fit_final_artifact(X_prosody, base["Calm"].to_numpy(dtype=float), False,
                       out / "confidence_model.joblib")

    metadata = {
        "step": 5,
        "status": "trained_and_evaluated",
        "participants": int(labels["participant_num"].nunique()),
        "sessions": int(len(labels)),
        "prosodic_features": len(prosody_cols),
        "clarity_sbert_model": SBERT_MODEL,
        "clarity_pca_components": PCA_COMPONENTS,
        "xgboost": XGB_PARAMS,
        "validation": "5-fold GroupKFold grouped by participant number",
        "relevance": "not trained; functional zero-shot Cross-Encoder remains unvalidated",
        "facial_features": "not included in primary Confidence model",
    }
    (out / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print(summaries.to_string(index=False))
    print(f"\nWrote Step 5 artifacts to: {out.resolve()}")


if __name__ == "__main__":
    main()
