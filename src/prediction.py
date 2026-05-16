"""
Prediction — Landslide probability prediction using Random Forest.

Risk score formula:
    risk_score = 0.4 * (rain / 100) + 0.3 * (soil_moisture / 100) + 0.3 * (tilt / 30)
    label = 1 if risk_score > 0.6 else 0

Model: RandomForestClassifier(n_estimators=200, max_depth=10,
                               min_samples_split=5, class_weight='balanced')
Decision threshold: 0.7 on predicted probability.
"""

import numpy as np
from sklearn.ensemble import RandomForestClassifier


def predict_landslide(sensors):
    """
    Predict landslide probability for each sensor location using a
    Random Forest trained on sensor features with a weighted risk-score
    labelling scheme and a 0.7 probability decision threshold.
    """
    # Build feature matrix for all sensors
    features = []
    for s in sensors:
        rain = s["rain"] if not np.isnan(s["rain"]) else 50.0
        soil_m = s["soil_moisture"] if not np.isnan(s["soil_moisture"]) else 50.0
        tilt_v = s["tilt"] if not np.isnan(s["tilt"]) else 15.0
        elev = s["elevation"] if s["elevation"] > 0 else 2500
        features.append([
            s["lat"], s["lng"], elev,
            min(rain, 100),
            min(soil_m, 100),
            min(tilt_v, 30),
            s["trust"],
            s["cluster"],
        ])
    X = np.array(features)

    # Ground-truth labels from the risk score formula
    y_binary = []
    for i, s in enumerate(sensors):
        risk_score = (
            0.4 * (X[i, 3] / 100) +     # rain
            0.3 * (X[i, 4] / 100) +      # soil_moisture
            0.3 * (X[i, 5] / 30)         # tilt
        )
        label = 1 if risk_score > 0.6 else 0
        y_binary.append(label)

    # Train Random Forest
    clf = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=5,
        class_weight='balanced',
        random_state=42,
    )
    clf.fit(X, y_binary)

    # Predict probabilities — adaptive threshold based on rainfall
    probs = clf.predict_proba(X)
    for i, s in enumerate(sensors):
        if probs.shape[1] == 2:
            prob = float(probs[i, 1])
        else:
            prob = float(y_binary[i])

        s["prediction"] = round(prob, 3)

        # Adaptive threshold: more sensitive during heavy rainfall
        rainfall = s["rain"] if not np.isnan(s["rain"]) else 50.0
        if rainfall > 80:
            threshold = 0.4   # more sensitive
        else:
            threshold = 0.6   # normal

        pred_label_val = 1 if prob > threshold else 0
        s["pred_binary"] = pred_label_val
        s["threshold_used"] = threshold

        # Human-readable label
        if prob >= 0.75:
            s["pred_label"] = "VERY HIGH"
        elif prob >= 0.50:
            s["pred_label"] = "HIGH"
        elif prob >= 0.30:
            s["pred_label"] = "MODERATE"
        else:
            s["pred_label"] = "LOW"
