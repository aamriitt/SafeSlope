import sys
import os
import random
import numpy as np
from flask import Flask, jsonify, render_template

# Add project root to path so we can import src modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.sensor_simulation import generate_sensors, RISK_LEVELS
from src.clustering import cluster_sensors, NUM_CLUSTERS
from src.trust_model import compute_trust_scores
from src.prediction import predict_landslide
from src.activation import activate_sensors
from src.road_analysis import analyze_road_segments

app = Flask(__name__)

# Cache for the simulation to avoid re-generating everything on every API call
# In a real app this would be a database or Redis
SIM_CACHE = {
    'sensors': None,
    'road_segments': None,
    'summary': None
}

def run_simulation():
    """Runs the full simulation pipeline and caches the result."""
    random.seed(42)
    
    sensors = generate_sensors()
    _ = cluster_sensors(sensors)
    compute_trust_scores(sensors)
    predict_landslide(sensors)
    activate_sensors(sensors)
    road_segments = analyze_road_segments(sensors)

    # Convert NumPy values to native Python types for JSON serialization
    for s in sensors:
        s['trust'] = float(s['trust'])
        s['prediction'] = float(s['prediction'])
        if np.isnan(s['soil_moisture']):
            s['soil_moisture'] = None
        else:
            s['soil_moisture'] = float(s['soil_moisture'])

        if np.isnan(s['rain']):
            s['rain'] = None
        else:
            s['rain'] = float(s['rain'])
            
        if np.isnan(s['tilt']):
            s['tilt'] = None
        else:
            s['tilt'] = float(s['tilt'])

    for seg in road_segments:
        seg['avg_prediction'] = float(seg['avg_prediction'])
        seg['max_prediction'] = float(seg['max_prediction'])

    n_faulty = sum(1 for s in sensors if s["faulty"])
    n_active = sum(1 for s in sensors if s.get("active", False))
    n_high_risk = sum(1 for s in sensors if s["prediction"] >= 0.5)
    avg_trust = np.mean([s["trust"] for s in sensors])
    n_clusters = len(set(s["cluster"] for s in sensors))

    SIM_CACHE['sensors'] = sensors
    SIM_CACHE['road_segments'] = road_segments
    SIM_CACHE['summary'] = {
        'total': len(sensors),
        'active': n_active,
        'faulty': n_faulty,
        'high_risk': n_high_risk,
        'clusters': n_clusters,
        'avg_trust': float(avg_trust)
    }

@app.route("/")
def index():
    """Serve the landing page."""
    return render_template("index.html")

@app.route("/api/network-status")
def network_status():
    """Returns the full sensor network data and summary."""
    run_simulation() # Refresh simulation on request (can be randomized by removing seed optionally)
    return jsonify({
        "status": "success",
        "summary": SIM_CACHE['summary'],
        "sensors": SIM_CACHE['sensors']
    })

@app.route("/api/road-analysis")
def road_analysis():
    """Returns the road risk analysis data."""
    if SIM_CACHE['road_segments'] is None:
        run_simulation()
    
    return jsonify({
        "status": "success",
        "road_segments": SIM_CACHE['road_segments']
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
