import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    silhouette_score,
    davies_bouldin_score,
    calinski_harabasz_score
)

import skfuzzy as fuzz
import umap
import hdbscan


def run_experiment(df):

    # ======================
    # 1. PREPROCESSING
    # ======================
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df)

    # ======================
    # 2. KMEANS
    # ======================
    kmeans = KMeans(n_clusters=3, random_state=42)
    labels_kmeans = kmeans.fit_predict(X_scaled)

    # ======================
    # 3. FCM
    # ======================
    cntr, u, _, _, _, _, _ = fuzz.cluster.cmeans(
        X_scaled.T,
        c=3,
        m=2,
        error=0.005,
        maxiter=1000
    )
    labels_fcm = np.argmax(u, axis=0)

    # ======================
    # 4. UMAP + HDBSCAN
    # ======================
    reducer = umap.UMAP(
        n_neighbors=15,
        min_dist=0.1,
        random_state=42
    )
    X_umap = reducer.fit_transform(X_scaled)

    hdb = hdbscan.HDBSCAN(min_cluster_size=10)
    labels_hdb = hdb.fit_predict(X_umap)

    # ======================
    # 5. EVALUATION FUNCTION
    # ======================
    def evaluate(X, labels):
        # remove noise untuk HDBSCAN
        mask = labels != -1

        if len(set(labels[mask])) <= 1:
            return {
                "silhouette": 0.0,
                "dbi": 999.0,
                "ch": 0.0
            }

        return {
            "silhouette": float(silhouette_score(X[mask], labels[mask])),
            "dbi": float(davies_bouldin_score(X[mask], labels[mask])),
            "ch": float(calinski_harabasz_score(X[mask], labels[mask]))
        }

    # ======================
    # 6. HITUNG METRIK
    # ======================
    eval_kmeans = evaluate(X_scaled, labels_kmeans)
    eval_fcm = evaluate(X_scaled, labels_fcm)
    eval_hdb = evaluate(X_umap, labels_hdb)

    # ======================
    # 7. SCORING BEST MODEL
    # ======================
    def score_metric(m):
        # semakin besar silhouette & CH bagus
        # semakin kecil DBI bagus
        return m["silhouette"] - m["dbi"] + (m["ch"] / 1000)

    scores = {
        "KMEANS": score_metric(eval_kmeans),
        "FCM": score_metric(eval_fcm),
        "HDBSCAN": score_metric(eval_hdb)
    }

    best_model = max(scores, key=scores.get)

    # ======================
    # 8. RETURN FINAL
    # ======================
    return {
        "kmeans": eval_kmeans,
        "fcm": eval_fcm,
        "hdbscan": eval_hdb,

        "labels": {
            "kmeans": labels_kmeans.tolist(),
            "fcm": labels_fcm.tolist(),
            "hdbscan": labels_hdb.tolist()
        },

        "best_algorithm": best_model
    }