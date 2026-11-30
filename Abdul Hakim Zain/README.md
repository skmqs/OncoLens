# Abdul Hakim Zain

**Assigned role:** ML Engineer

## Contribution summary

The files in this folder document the ML training and model-export work represented in the project: loading and preparing the Wisconsin Breast Cancer dataset, fitting three scikit-learn pipelines, evaluating them on the held-out split, and exporting/verifying ONNX models. The ONNX files are the generated model deliverables used by the browser application.

## File-by-file contributions

| File | Contribution represented |
|---|---|
| `ml/train_and_export.py` | Loads the Scikit-learn breast cancer dataset and feature names; checks the 0=malignant / 1=benign class mapping; creates the stratified 80/20 train/test split; defines the StandardScaler + Logistic Regression and SVM pipelines and the Random Forest pipeline; fits and evaluates each model; exports ONNX files; and compares ONNX predictions and probabilities with Scikit-learn outputs. The script also writes the generated dataset and evaluation JSON artifacts. |
| `public/models/logistic_regression.onnx` | Exported Logistic Regression pipeline for browser-side inference. |
| `public/models/random_forest.onnx` | Exported Random Forest pipeline for browser-side inference. |
| `public/models/svm.onnx` | Exported Support Vector Machine pipeline for browser-side inference. |

## Scope and provenance

These are copies of project files included as contribution evidence; the project originals remain in place. The training script is shared with the Researcher & Tester folder because the same script contains both model-development and evaluation/feature-analysis code. Identical copies indicate shared project material, not independent authorship by themselves.
