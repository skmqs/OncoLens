# Umme Haney Jarin

**Assigned role:** Researcher & Tester

## Contribution summary

This folder gathers the project's evaluation outputs, feature-analysis implementation, and the frontend views that present those results. The generated JSON files are copies of the actual project artifacts, and the source files are included as they exist in the application.

## File-by-file contributions

| File | Contribution represented |
|---|---|
| `ml/train_and_export.py` | Shared copy with Abdul Hakim Zain's folder. The evaluation and analysis portions compute held-out accuracy, malignant-class precision/recall/F1, and confusion matrices; derive Logistic Regression coefficients, Random Forest importances, and SVM permutation importances; select a default by malignant-class recall then F1; and check ONNX outputs against scikit-learn. Its presence is shared project code, not evidence of separate authorship. |
| `public/data/confusion_matrices.json` | Generated test-set confusion matrices for Logistic Regression, Random Forest, and SVM, with class labels for reviewing correct classifications and errors. |
| `public/data/dataset_stats.json` | Generated sample counts, the ordered 30 dataset feature names, class names, and class-to-label mapping. It contains dataset-level summaries, not per-feature measurements or statistical summaries. |
| `public/data/feature_importance.json` | Generated feature-analysis values and ordered feature names: Logistic Regression coefficients, Random Forest feature importances, and SVM permutation importances. |
| `public/data/model_metrics.json` | Generated accuracy, malignant-class precision/recall/F1, and selected default-model metadata for each classifier. |
| `src/featureGroups.js` | Defines the 30 prediction feature names in dataset order and groups the mean, standard-error, and worst measurements for presentation in the input interface. |
| `src/pages/Analytics.jsx` | Renders the confusion matrix, model metric charts, and selectable feature-importance visualization using generated artifacts. |
| `src/pages/ModelComparison.jsx` | Presents the model performance table and charts, marks best metric values, and lets the user select a metric for highlighting. |

## Scope and provenance

Files are copies of existing project code and generated artifacts; the originals remain in the application. The training script is shared with Zain's folder, and the Analytics and Model Comparison pages are shared with Shadeed's application bundle. These overlapping copies support project traceability and do not, by themselves, establish independent authorship. No results were fabricated or regenerated for this folder.
