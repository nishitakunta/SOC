import pandas as pd
from sklearn.ensemble import IsolationForest
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

try:

    logs = pd.read_csv(
        "datasets/parsed_logs.csv"
    )

    if logs.empty:

        features = pd.DataFrame(
            columns=[
                "ip",
                "request_count",
                "error_count",
                "unique_urls",
                "anomaly",
                "anomaly_label"
            ]
        )

    else:

        grouped = logs.groupby("ip")

        features = pd.DataFrame({
            "ip": grouped.size().index,
            "request_count": grouped.size().values,
            "error_count": grouped["status"].apply(
                lambda x: (x >= 400).sum()
            ).values,
            "unique_urls": grouped["url"].nunique().values
        })

        X = features[
            [
                "request_count",
                "error_count",
                "unique_urls"
            ]
        ]

        contamination = 0.20

        model = IsolationForest(
            contamination=contamination,
            random_state=42
        )

        features["anomaly"] = model.fit_predict(X)

        features["anomaly_label"] = features[
            "anomaly"
        ].map({
            1: "Normal",
            -1: "Anomaly"
        })

        logger.info(
            f"Detected {(features['anomaly']==-1).sum()} anomalies"
        )

    features.to_csv(
        "datasets/anomalies.csv",
        index=False
    )

    print(features.head())

except Exception as e:

    logger.error(str(e))

    pd.DataFrame().to_csv(
        "datasets/anomalies.csv",
        index=False
    )

    raise