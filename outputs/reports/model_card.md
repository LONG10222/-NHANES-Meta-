# Model Card: NHANES-Based Diabetic Foot Proxy Risk Model

## Purpose

This model is a non-diagnostic risk提示 prototype for course demonstration, research training and health education.

## Data Source

- Preferred source: public NHANES files from CDC/NCHS.
- Current training used synthetic demo fallback: `False`.

## Population and Label

The pipeline screens diabetes status by self-reported diagnosis, HbA1c, fasting glucose, insulin use or oral diabetes medication use when variables are available.

The target is `diabetic_foot_proxy_high_risk`, a proxy label based on risk-factor accumulation. It is not a clinical diabetic foot diagnosis.

## Metrics

```json
{'auc': 0.9876823522733723, 'accuracy': 0.9456521739130435, 'recall': 0.9461883408071748, 'precision': 0.9419642857142857, 'f1': 0.9440715883668904, 'brier_score': 0.08191789690044726, 'confusion_matrix': [[224, 13], [12, 211]], 'threshold': 0.5}
```

## Limitations and Bias Risk

- NHANES is cross-sectional and not designed as a diabetic foot treatment or diagnosis dataset.
- Some important variables may be absent in selected cycles.
- The proxy label can encode assumptions and should be validated before any real-world use.
- The model must not be used for diagnosis, treatment decisions or medication advice.

## Safety Statement

If foot ulceration, infection, fever, worsening pain, black discoloration or worsening numbness occurs, seek medical care promptly.
