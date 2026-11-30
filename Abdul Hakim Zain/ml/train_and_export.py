"""
Breast Cancer Prediction System - ML Training & ONNX Export Script
Trains Logistic Regression, Random Forest, and SVM on the Wisconsin Breast Cancer dataset,
evaluates each model, and exports all three to ONNX format for browser inference.
"""

import json
import os
import warnings
import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report
)
from sklearn.inspection import permutation_importance

# ONNX export
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType
import onnxruntime as rt

warnings.filterwarnings("ignore")

# ─── Paths ───────────────────────────────────────────────────────────────────
OUT_MODELS = "../public/models"
OUT_DATA   = "../public/data"

os.makedirs(OUT_MODELS, exist_ok=True)
os.makedirs(OUT_DATA,   exist_ok=True)

# ─── Load Dataset ─────────────────────────────────────────────────────────────
data = load_breast_cancer()
X, y = data.data.astype(np.float32), data.target   # 0=malignant, 1=benign

# IMPORTANT: sklearn maps  0→malignant, 1→benign  — verify explicitly
assert data.target_names[0] == "malignant", "Class mapping mismatch!"
assert data.target_names[1] == "benign",    "Class mapping mismatch!"

feature_names = list(data.feature_names)
print(f"Dataset: {X.shape[0]} samples, {X.shape[1]} features")
print(f"Classes: {dict(zip(data.target_names, [int((y==i).sum()) for i in range(2)]))}")

# Save dataset statistics
dataset_stats = {
    "totalSamples":    int(X.shape[0]),
    "malignantCount":  int((y == 0).sum()),
    "benignCount":     int((y == 1).sum()),
    "featureCount":    int(X.shape[1]),
    "featureNames":    feature_names,
    "classNames":      list(data.target_names),
    "classMapping":    {"0": "malignant", "1": "benign"},
}
with open(f"{OUT_DATA}/dataset_stats.json", "w") as f:
    json.dump(dataset_stats, f, indent=2)
print("✓ dataset_stats.json written")

# ─── Train / Test Split ───────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ─── Define Pipelines ────────────────────────────────────────────────────────
pipelines = {
    "logistic_regression": Pipeline([
        ("scaler", StandardScaler()),
        ("model",  LogisticRegression(C=1.0, max_iter=10000, random_state=42,
                                       solver="lbfgs")),
    ]),
    "random_forest": Pipeline([
        ("model", RandomForestClassifier(
            n_estimators=200, max_depth=None, min_samples_split=2,
            random_state=42, n_jobs=-1
        )),
    ]),
    "svm": Pipeline([
        ("scaler", StandardScaler()),
        ("model",  SVC(C=1.0, kernel="rbf", gamma="scale",
                       probability=True, random_state=42)),
    ]),
}

POSITIVE_CLASS = 0   # malignant is the positive class for recall focus

# ─── Train, Evaluate, Export ─────────────────────────────────────────────────
metrics_all  = {}
confusion_all = {}
importance_all = {}

for name, pipe in pipelines.items():
    print(f"\n── {name} ──")
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    y_prob = pipe.predict_proba(X_test)

    acc  = float(accuracy_score(y_test, y_pred))
    prec = float(precision_score(y_test, y_pred, pos_label=POSITIVE_CLASS))
    rec  = float(recall_score(y_test, y_pred, pos_label=POSITIVE_CLASS))
    f1   = float(f1_score(y_test, y_pred, pos_label=POSITIVE_CLASS))
    cm   = confusion_matrix(y_test, y_pred).tolist()

    print(f"  Accuracy:  {acc:.4f}")
    print(f"  Precision: {prec:.4f}  Recall: {rec:.4f}  F1: {f1:.4f}")
    print(f"  Confusion matrix:\n{np.array(cm)}")

    metrics_all[name] = {
        "accuracy":  round(acc, 4),
        "precision": round(prec, 4),
        "recall":    round(rec, 4),
        "f1":        round(f1, 4),
    }
    confusion_all[name] = {
        "matrix": cm,
        "labels": ["malignant", "benign"],
    }

    # ── Feature importance ──────────────────────────────────────────────
    model_step = pipe.named_steps["model"]

    if name == "logistic_regression":
        # Coefficients for the malignant class (class index 0)
        coef = model_step.coef_[0]
        imp_values = coef.tolist()
        imp_type = "coefficients"

    elif name == "random_forest":
        imp_values = model_step.feature_importances_.tolist()
        imp_type = "feature_importances"

    else:  # SVM — permutation importance on test set
        perm = permutation_importance(
            pipe, X_test, y_test,
            n_repeats=10, random_state=42, scoring="f1_macro"
        )
        imp_values = perm.importances_mean.tolist()
        imp_type = "permutation_importance"

    importance_all[name] = {
        "type":   imp_type,
        "values": imp_values,
        "featureNames": feature_names,
    }

    # ── ONNX Export ──────────────────────────────────────────────────────
    initial_type = [("float_input", FloatTensorType([None, X.shape[1]]))]

    extra_config = {}
    # Disable ZipMap so probabilities come back as float arrays
    extra_config["zipmap"] = False

    onnx_model = convert_sklearn(
        pipe,
        initial_types=initial_type,
        target_opset=17,
        options={id(pipe): {"zipmap": False}},
    )

    onnx_path = f"{OUT_MODELS}/{name}.onnx"
    with open(onnx_path, "wb") as f:
        f.write(onnx_model.SerializeToString())
    print(f"  ONNX exported → {onnx_path}")

    # ── Verify ONNX vs Sklearn ────────────────────────────────────────────
    sess = rt.InferenceSession(onnx_path)
    input_name = sess.get_inputs()[0].name
    onnx_preds, onnx_probs = sess.run(None, {input_name: X_test})

    sklearn_classes = y_pred
    onnx_classes    = onnx_preds

    mismatch = (sklearn_classes != onnx_classes).sum()
    prob_diff = np.abs(y_prob - onnx_probs).max()
    print(f"  ONNX verify — class mismatches: {mismatch}, max prob diff: {prob_diff:.6f}")
    assert mismatch == 0,         f"Class mismatch for {name}!"
    assert prob_diff < 1e-4,      f"Probability mismatch for {name}: {prob_diff}"
    print(f"  ✓ ONNX verified")

# ─── Select Default Model ─────────────────────────────────────────────────────
# Choose based on recall (malignant detection) then F1
best = max(metrics_all, key=lambda k: (metrics_all[k]["recall"], metrics_all[k]["f1"]))
print(f"\nDefault model: {best}")

# ─── Write JSON Artifacts ──────────────────────────────────────────────────────
model_metrics = {
    "models": {
        "logistic_regression": {"displayName": "Logistic Regression", **metrics_all["logistic_regression"]},
        "random_forest":       {"displayName": "Random Forest",        **metrics_all["random_forest"]},
        "svm":                 {"displayName": "Support Vector Machine", **metrics_all["svm"]},
    },
    "defaultModel":    best,
    "positiveClass":   "malignant",
    "positiveClassIdx": POSITIVE_CLASS,
}
with open(f"{OUT_DATA}/model_metrics.json", "w") as f:
    json.dump(model_metrics, f, indent=2)
print("✓ model_metrics.json written")

with open(f"{OUT_DATA}/confusion_matrices.json", "w") as f:
    json.dump(confusion_all, f, indent=2)
print("✓ confusion_matrices.json written")

with open(f"{OUT_DATA}/feature_importance.json", "w") as f:
    json.dump(importance_all, f, indent=2)
print("✓ feature_importance.json written")

# ─── Save a sample input (from actual test set) ───────────────────────────────
sample_idx  = 0
sample_data = X_test[sample_idx].tolist()
sample_label = int(y_test[sample_idx])

sample_export = {
    "values": sample_data,
    "trueLabel": sample_label,
    "trueLabelName": data.target_names[sample_label],
    "featureNames": feature_names,
}
with open(f"{OUT_DATA}/sample_input.json", "w") as f:
    json.dump(sample_export, f, indent=2)
print("✓ sample_input.json written")

print("\n✓ All artifacts generated successfully.")
print(f"  ONNX models → {OUT_MODELS}/")
print(f"  JSON data   → {OUT_DATA}/")
