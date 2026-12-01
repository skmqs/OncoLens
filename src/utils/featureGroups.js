/**
 * Feature groups for the prediction form.
 * Matches sklearn's load_breast_cancer feature ordering exactly.
 */
export const FEATURE_NAMES = [
  "mean radius","mean texture","mean perimeter","mean area","mean smoothness",
  "mean compactness","mean concavity","mean concave points","mean symmetry","mean fractal dimension",
  "radius error","texture error","perimeter error","area error","smoothness error",
  "compactness error","concavity error","concave points error","symmetry error","fractal dimension error",
  "worst radius","worst texture","worst perimeter","worst area","worst smoothness",
  "worst compactness","worst concavity","worst concave points","worst symmetry","worst fractal dimension",
];

export const CHARACTERISTICS = [
  "Radius","Texture","Perimeter","Area","Smoothness",
  "Compactness","Concavity","Concave Points","Symmetry","Fractal Dimension",
];

export const GROUPS = [
  {
    id: "mean",
    label: "Mean Measurements",
    description: "Average values of cell nucleus measurements",
    color: "navy",
    features: FEATURE_NAMES.slice(0, 10).map((name, i) => ({
      key: name,
      label: CHARACTERISTICS[i],
      index: i,
      unit: getUnit(CHARACTERISTICS[i]),
      hint: getHint(CHARACTERISTICS[i], "mean"),
    })),
  },
  {
    id: "se",
    label: "Standard Error Measurements",
    description: "Standard error of cell nucleus measurements",
    color: "teal",
    features: FEATURE_NAMES.slice(10, 20).map((name, i) => ({
      key: name,
      label: CHARACTERISTICS[i],
      index: i + 10,
      unit: getUnit(CHARACTERISTICS[i]),
      hint: getHint(CHARACTERISTICS[i], "se"),
    })),
  },
  {
    id: "worst",
    label: "Worst Measurements",
    description: "Largest (worst) values of cell nucleus measurements",
    color: "rose",
    features: FEATURE_NAMES.slice(20, 30).map((name, i) => ({
      key: name,
      label: CHARACTERISTICS[i],
      index: i + 20,
      unit: getUnit(CHARACTERISTICS[i]),
      hint: getHint(CHARACTERISTICS[i], "worst"),
    })),
  },
];

function getUnit(char) {
  if (["Radius","Perimeter"].includes(char)) return "μm";
  if (char === "Area") return "μm²";
  return "";
}

function getHint(char, group) {
  const ranges = {
    mean: {
      "Radius": "6–28",          "Texture": "9–40",
      "Perimeter": "43–188",     "Area": "143–2501",
      "Smoothness": "0.05–0.16", "Compactness": "0.02–0.35",
      "Concavity": "0–0.43",     "Concave Points": "0–0.20",
      "Symmetry": "0.11–0.30",   "Fractal Dimension": "0.05–0.10",
    },
    se: {
      "Radius": "0.1–2.9",       "Texture": "0.4–4.9",
      "Perimeter": "0.8–22",     "Area": "6–542",
      "Smoothness": "0.001–0.03","Compactness": "0.002–0.14",
      "Concavity": "0–0.40",     "Concave Points": "0–0.05",
      "Symmetry": "0.01–0.08",   "Fractal Dimension": "0.001–0.03",
    },
    worst: {
      "Radius": "7–36",          "Texture": "12–49",
      "Perimeter": "50–251",     "Area": "185–4254",
      "Smoothness": "0.07–0.22", "Compactness": "0.03–1.06",
      "Concavity": "0–1.25",     "Concave Points": "0–0.29",
      "Symmetry": "0.16–0.66",   "Fractal Dimension": "0.06–0.21",
    },
  };
  return ranges[group]?.[char] ?? "";
}
