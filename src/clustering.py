"""
Clustering — Assign sensors to spatial clusters using KMeans.
"""

import numpy as np
from sklearn.cluster import KMeans

NUM_CLUSTERS = 5


def cluster_sensors(sensors, n_clusters=NUM_CLUSTERS):
    """Assign each sensor to a spatial cluster using KMeans on lat/lng."""
    coords = np.array([[s["lat"], s["lng"]] for s in sensors])
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(coords)
    for s, label in zip(sensors, labels):
        s["cluster"] = int(label)
    return kmeans
