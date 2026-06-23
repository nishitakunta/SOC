import pandas as pd
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

try:

    risk = pd.read_csv(
        "datasets/risk_scores.csv"
    )

    anomalies = pd.read_csv(
        "datasets/anomalies.csv"
    )

    if risk.empty:

        logger.warning("No risk scores found")

        merged = pd.DataFrame(
            columns=[
                "ip",
                "risk_score",
                "threat",
                "anomaly_label",
                "final_score",
                "priority"
            ]
        )

    else:

        # Ensure anomaly column exists

        if "anomaly_label" not in anomalies.columns:
            anomalies["anomaly_label"] = "Normal"

        merged = risk.merge(
            anomalies[["ip", "anomaly_label"]],
            on="ip",
            how="left"
        )

        merged["anomaly_label"] = (
            merged["anomaly_label"]
            .fillna("Normal")
        )

        merged["final_score"] = (
            merged["risk_score"]
        )

        merged.loc[
            merged["anomaly_label"] == "Anomaly",
            "final_score"
        ] += 2

        def classify(score):

            if score >= 80:
                return "Critical"

            elif score >= 60:
                return "High"

            elif score >= 30:
                return "Medium"

            else:
                return "Low"

        merged["priority"] = (
            merged["final_score"]
            .apply(classify)
        )

        merged = merged[
            [
                "ip",
                "risk_score",
                "threat",
                "anomaly_label",
                "final_score",
                "priority"
            ]
        ]

        logger.info(
            f"Processed {len(merged)} IPs"
        )

    merged.to_csv(
        "datasets/final_risk_scores.csv",
        index=False
    )

    print(merged.head())

except Exception as e:

    logger.error(
        f"Risk Engine Error: {str(e)}"
    )

    pd.DataFrame(
        columns=[
            "ip",
            "risk_score",
            "threat",
            "anomaly_label",
            "final_score",
            "priority"
        ]
    ).to_csv(
        "datasets/final_risk_scores.csv",
        index=False
    )

    raise