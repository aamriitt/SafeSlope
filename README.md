# SafeSlope — Predictive Geotechnical Intelligence

An adaptive, trust-aware sensor network leveraging machine learning for real-time landslide risk prediction and proactive crisis analytics.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4-F7931E?logo=scikit-learn&logoColor=white)

---

## Overview

SafeSlope simulates a network of **5,000 landslide-monitoring sensors** deployed across the Himalayan belt. The system validates sensor readings through a multi-layered trust model, clusters sensors spatially using KMeans, and predicts landslide probability using a Random Forest classifier — all served through a real-time Flask dashboard.

### Key Results

| Metric | Value |
|---|---|
| Total Sensors | 5,000 |
| Spatial Clusters | 5 (KMeans) |
| Prediction Accuracy | 99.60% |
| F1 Score | 99.37% |
| Precision | 98.99% |
| Recall | 99.75% |
| Fault-Detection Accuracy | 95.96% |
| High-Risk Predictions | ~1,586 per run |
| Average Trust Score | 0.90 / 1.00 |
| Power Savings | ~7.7% (dynamic deactivation) |
| Road Segments Analyzed | 4 major highways |
| End-to-End Latency | ~3.3 seconds |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Flask Web Server                      │
│                   (app/server.py)                        │
├──────────┬──────────┬───────────┬───────────┬───────────┤
│ Sensor   │ KMeans   │  Trust    │ Random    │  Road     │
│ Simul.   │ Cluster  │  Model   │ Forest    │ Analysis  │
│ (5000)   │ (k=5)    │ (0-1.0)  │ Predict   │ (4 segs)  │
└──────────┴──────────┴───────────┴───────────┴───────────┘
   src/         src/       src/        src/        src/
 sensor_    clustering  trust_     prediction  road_
 simulation    .py      model.py     .py       analysis.py
    .py
```

### Pipeline

1. **Sensor Simulation** — Generates 5,000 sensors with lat/lng, elevation, soil moisture, rainfall, tilt, and fault injection (stuck / spike / dropout at 12% probability).
2. **Spatial Clustering** — KMeans groups sensors into 5 geographic clusters for localized analysis.
3. **Trust Scoring** — Each sensor gets a trust score (0.0–1.0) based on reading validity, range plausibility, neighbor consistency, and stuck-at-zero detection.
4. **Landslide Prediction** — Random Forest classifier (`n_estimators=200, max_depth=10, class_weight='balanced'`) with adaptive rainfall-based thresholds.
5. **Sensor Activation** — Dynamically deactivates untrusted / faulty sensors to conserve power (~7.7% savings).
6. **Road Risk Analysis** — Evaluates landslide risk for 4 major Himalayan highway segments based on nearby sensor predictions.

---

## Tech Stack

- **Backend**: Python, Flask
- **ML & Data**: scikit-learn (Random Forest, KMeans), NumPy
- **Frontend**: HTML5, CSS3, Vanilla JavaScript, Chart.js, HTML5 Canvas

---

## Getting Started

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/aamriitt/SafeSlope.git
cd SafeSlope

# Install dependencies
pip install -r requirements.txt

# Run the dashboard server
python app/server.py
```

Then open [http://localhost:5000](http://localhost:5000) in your browser.

### CLI Dashboard

```bash
python app/dashboard.py
```

---

## Project Structure

```
SafeSlope/
├── app/
│   ├── server.py              # Flask API server
│   ├── dashboard.py           # CLI dashboard (print summary)
│   ├── static/
│   │   ├── css/style.css      # UI styles
│   │   └── js/app.js          # Frontend logic & charts
│   └── templates/
│       └── index.html         # Landing page
├── src/
│   ├── sensor_simulation.py   # Sensor data generation
│   ├── clustering.py          # KMeans spatial clustering
│   ├── trust_model.py         # Trust score computation
│   ├── prediction.py          # Random Forest prediction
│   ├── activation.py          # Dynamic sensor activation
│   └── road_analysis.py       # Road infrastructure risk
├── data/                      # Data files
├── notebooks/                 # Jupyter notebooks
├── results/                   # Output results
├── requirements.txt
└── README.md
```

---

## License

This project is developed for academic research purposes.
