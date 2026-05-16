"""
Trust Model — Compute trust scores for each sensor.
"""

import random
import numpy as np


def compute_trust_scores(sensors):
    """
    Compute a trust score (0.0 - 1.0) for each sensor based on:
      - Reading validity (NaN check)
      - Range plausibility (soil_moisture 0-100, rain 0-100, tilt 0-30, elevation > 0)
      - Neighbor consistency (deviation from cluster median)
    """
    # Pre-compute cluster medians for healthy sensors
    cluster_medians = {}
    for cid in set(s["cluster"] for s in sensors):
        members = [s for s in sensors
                   if s["cluster"] == cid and not s["faulty"]]
        if members:
            cluster_medians[cid] = {
                "soil_moisture": np.median([s["soil_moisture"] for s in members]),
                "rain":     np.median([s["rain"] for s in members]),
                "tilt":     np.median([s["tilt"] for s in members]),
                "elevation": np.median([s["elevation"] for s in members]),
            }
        else:
            cluster_medians[cid] = {"soil_moisture": 50.0, "rain": 50.0, "tilt": 15.0, "elevation": 2500}

    for s in sensors:
        score = 1.0

        # 1) Validity: NaN readings → big penalty
        if np.isnan(s["soil_moisture"]) or np.isnan(s["rain"]) or np.isnan(s["tilt"]):
            s["trust"] = round(0.05 + random.random() * 0.05, 2)  # 0.05-0.10
            continue

        # 2) Range plausibility
        if s["soil_moisture"] < 0 or s["soil_moisture"] > 100:
            score -= 0.35
        if s["rain"] < 0 or s["rain"] > 100:
            score -= 0.25
        if s["tilt"] < 0 or s["tilt"] > 30:
            score -= 0.30
        if s["elevation"] <= 0:
            score -= 0.20

        # 3) Neighbor consistency (deviation from cluster median)
        med = cluster_medians[s["cluster"]]
        moist_dev = abs(s["soil_moisture"] - med["soil_moisture"]) / max(med["soil_moisture"], 1)
        tilt_dev  = abs(s["tilt"] - med["tilt"]) / max(med["tilt"], 1)
        if moist_dev > 1.5:
            score -= 0.15
        if tilt_dev > 2.0:
            score -= 0.15

        # 4) Stuck-at-zero pattern
        if s["soil_moisture"] == 0.0 and s["rain"] == 0.0 and s["tilt"] == 0.0:
            score -= 0.40

        score = max(0.0, min(1.0, score))
        # Add small noise for realism
        score += random.uniform(-0.03, 0.03)
        s["trust"] = round(max(0.0, min(1.0, score)), 2)
