"""
Road Analysis — Analyze road segments for landslide risk exposure.

This module evaluates road segments that pass through or near
high-risk sensor zones, computing aggregate risk scores for
transportation safety planning.
"""

import numpy as np


def analyze_road_segments(sensors, road_segments=None):
    """
    Evaluate each road segment's exposure to landslide risk
    based on nearby sensor predictions.

    Parameters
    ----------
    sensors : list[dict]
        List of sensor dicts with 'lat', 'lng', 'prediction' keys.
    road_segments : list[dict] or None
        List of road segment dicts with 'start' and 'end' (lat, lng) keys.
        If None, generates sample segments.

    Returns
    -------
    list[dict]  — road segments annotated with risk scores.
    """
    if road_segments is None:
        # Generate sample road segments across the sensor region
        road_segments = [
            {"id": "R-001", "name": "NH-10 (Gangtok Hwy)",
             "start": (27.3, 85.3), "end": (28.0, 86.0)},
            {"id": "R-002", "name": "Prithvi Highway",
             "start": (27.5, 85.5), "end": (28.2, 86.5)},
            {"id": "R-003", "name": "Arniko Highway",
             "start": (27.1, 85.8), "end": (27.9, 86.8)},
            {"id": "R-004", "name": "Tribhuvan Highway",
             "start": (27.2, 85.2), "end": (27.8, 85.9)},
        ]

    proximity_threshold = 0.25  # degrees (~25 km)

    for seg in road_segments:
        mid_lat = (seg["start"][0] + seg["end"][0]) / 2
        mid_lng = (seg["start"][1] + seg["end"][1]) / 2

        nearby = [
            s for s in sensors
            if abs(s["lat"] - mid_lat) < proximity_threshold
            and abs(s["lng"] - mid_lng) < proximity_threshold
        ]

        if nearby:
            seg["avg_prediction"] = round(
                np.mean([s["prediction"] for s in nearby]), 3
            )
            seg["max_prediction"] = round(
                max(s["prediction"] for s in nearby), 3
            )
            seg["nearby_sensors"] = len(nearby)
        else:
            seg["avg_prediction"] = 0.0
            seg["max_prediction"] = 0.0
            seg["nearby_sensors"] = 0

        # Risk label
        p = seg["max_prediction"]
        if p >= 0.75:
            seg["road_risk"] = "CRITICAL"
        elif p >= 0.50:
            seg["road_risk"] = "HIGH"
        elif p >= 0.30:
            seg["road_risk"] = "MODERATE"
        else:
            seg["road_risk"] = "LOW"

    return road_segments
