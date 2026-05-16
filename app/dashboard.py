# Landslide Sensor Network — Dashboard
"""
Streamlit dashboard for monitoring the landslide sensor network.

Run with:
    streamlit run app/dashboard.py
"""

import sys
import os

# Add project root to path so we can import src modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import random
import numpy as np

from src.sensor_simulation import generate_sensors, RISK_LEVELS, RISK_COLORS, NUM_SENSORS
from src.clustering import cluster_sensors, NUM_CLUSTERS
from src.trust_model import compute_trust_scores
from src.prediction import predict_landslide
from src.activation import activate_sensors
from src.road_analysis import analyze_road_segments


def main():
    """Run the full pipeline and print a summary."""
    random.seed(42)
    sensors = generate_sensors()
    kmeans = cluster_sensors(sensors)
    compute_trust_scores(sensors)
    predict_landslide(sensors)
    active_count = activate_sensors(sensors)
    road_segments = analyze_road_segments(sensors)

    # ── Summary ─────────────────────────────────────────────
    n_faulty = sum(1 for s in sensors if s["faulty"])
    n_high_risk = sum(1 for s in sensors if s["prediction"] >= 0.5)
    avg_trust = np.mean([s["trust"] for s in sensors])
    counts = {r: sum(1 for s in sensors if s["risk"] == r) for r in RISK_LEVELS}

    print(f"Generated {len(sensors)} sensors ({n_faulty} faulty, {NUM_CLUSTERS} clusters)")
    print(f"  Active: {active_count}  |  Avg trust: {avg_trust:.2f}  |  High-risk predictions: {n_high_risk}")
    for risk, count in counts.items():
        print(f"  {risk.capitalize():>8}: {count}")
    print(f"  {'Faulty':>8}: {n_faulty}")

    # Cluster summary
    print()
    for cid in range(NUM_CLUSTERS):
        members = [s for s in sensors if s["cluster"] == cid]
        n_f = sum(1 for s in members if s["faulty"])
        avg_t = np.mean([s["trust"] for s in members])
        avg_p = np.mean([s["prediction"] for s in members])
        print(f"  Cluster {cid}: {len(members):>2} sensors  "
              f"trust={avg_t:.2f}  pred={avg_p:.2f}  ({n_f} faulty)")

    # Road segment summary
    print()
    print("Road Segment Risk Assessment:")
    for seg in road_segments:
        print(f"  {seg['id']} {seg['name']:<25s}  "
              f"risk={seg['road_risk']:<8s}  "
              f"max_pred={seg['max_prediction']:.1%}  "
              f"nearby={seg['nearby_sensors']}")

    # Sensor positions table
    print()
    hdr = (f"{'ID':<8} {'C':>1} {'Lat':>8} {'Lng':>8} {'Elev':>6} "
           f"{'Moist%':>6} {'Tilt':>5} {'Risk':>8} {'Trust':>5} {'Pred':>5} {'Label':>9}  {'Status'}")
    print(hdr)
    print("-" * len(hdr))
    for s in sensors:
        elev_str = f"{s['elevation']:>6d}" if s['elevation'] >= 0 else "   N/A"
        moist_str = f"{s['soil_moisture']:>6.1f}" if not np.isnan(s['soil_moisture']) else "   N/A"
        tilt_str = f"{s['tilt']:>5.1f}" if not np.isnan(s['tilt']) else "  N/A"
        status = f"FAULTY ({s['fault_type']})" if s["faulty"] else "OK"
        print(
            f"{s['id']:<8} {s['cluster']:>1d} {s['lat']:>8.4f} {s['lng']:>8.4f} {elev_str} "
            f"{moist_str} {tilt_str} {s['risk']:>8} {s['trust']:>5.2f} "
            f"{s['prediction']:>5.1%} {s['pred_label']:>9}  {status}"
        )


if __name__ == "__main__":
    main()
