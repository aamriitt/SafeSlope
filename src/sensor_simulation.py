"""
Sensor Simulation — Generate random landslide-monitoring sensors.
"""

import random
import numpy as np

# ── Configuration ───────────────────────────────────────────
NUM_SENSORS = 5000
FAULTY_PROBABILITY = 0.12      # 12% chance a sensor is faulty
LAT_RANGE = (27.0, 28.5)      # approximate Himalayan belt
LNG_RANGE = (85.0, 87.0)
ELEV_RANGE = (800, 4200)       # meters

RISK_LEVELS = ["low", "medium", "high", "critical"]
RISK_WEIGHTS = [0.40, 0.30, 0.20, 0.10]
RISK_COLORS = {
    "low": "#34d399",
    "medium": "#fbbf24",
    "high": "#fb923c",
    "critical": "#f87171",
}
FAULTY_COLOR = "#6b7280"
CLUSTER_COLORS = ["#60a5fa", "#a78bfa", "#f472b6", "#34d399", "#fbbf24",
                  "#fb923c", "#38bdf8", "#e879f9"]


def generate_sensors(n=NUM_SENSORS):
    """Generate n random sensors with lat, lng, elevation, risk, and optional faults."""
    sensors = []
    for i in range(1, n + 1):
        risk = random.choices(RISK_LEVELS, weights=RISK_WEIGHTS, k=1)[0]
        faulty = random.random() < FAULTY_PROBABILITY

        if faulty:
            # Faulty sensors produce anomalous / out-of-range readings
            fault_type = random.choice(["stuck", "spike", "dropout"])
            soil_moisture = {
                "stuck":   0.0,                              # sensor stuck at zero
                "spike":   round(random.uniform(150, 999), 1),  # impossibly high
                "dropout": float("nan"),                     # no reading
            }[fault_type]
            rain = {
                "stuck":   0.0,
                "spike":   round(random.uniform(200, 500), 1),
                "dropout": float("nan"),
            }[fault_type]
            tilt = {
                "stuck":   0.0,
                "spike":   round(random.uniform(90, 180), 2),   # impossibly high
                "dropout": float("nan"),
            }[fault_type]
            elevation = random.randint(*ELEV_RANGE) if fault_type != "dropout" else -1
        else:
            fault_type = None
            soil_moisture = round(random.uniform(20, 90), 1)
            rain = round(random.uniform(0, 100), 1)
            tilt = round(random.uniform(0, 30), 2)
            elevation = random.randint(*ELEV_RANGE)

        sensors.append({
            "id": f"S-{i:04d}",
            "lat": round(random.uniform(*LAT_RANGE), 4),
            "lng": round(random.uniform(*LNG_RANGE), 4),
            "elevation": elevation,
            "soil_moisture": soil_moisture,
            "rain": rain,
            "tilt": tilt,
            "risk": risk,
            "faulty": faulty,
            "fault_type": fault_type,
        })
    return sensors
