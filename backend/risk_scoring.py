import pandas as pd
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

try:

    df = pd.read_csv(
        "datasets/security_alerts.csv"
    )

    if df.empty:

        logger.warning("No security alerts to score")

        risk = pd.DataFrame(
            columns=[
                "ip",
                "risk_score",
                "threat"
            ]
        )

    else:

        scores = {}

        threat_weights = {
            "Recon Activity": 1,
            "Port Scan": 2,
            "Brute Force": 3,
            "Credential Stuffing": 4,
            "XSS": 4,
            "SQL Injection": 5,
            "Directory Traversal": 5,
            "Command Injection": 7
        }

        for _, row in df.iterrows():

            ip = row["ip"]
            threat = row["threat"]

            # Ignore normal traffic
            if threat == "Normal":
                continue

            if ip not in scores:
                scores[ip] = 0

            scores[ip] += threat_weights.get(
                threat,
                0
            )

        risk_rows = []

        for ip, score in scores.items():

            ip_events = df[
                df["ip"] == ip
            ]

            attack_events = ip_events[
                ip_events["threat"] != "Normal"
            ]

            if attack_events.empty:

                top_threat = "Normal"

            else:

                top_threat = (
                    attack_events["threat"]
                    .value_counts()
                    .idxmax()
                )

            risk_rows.append({
                "ip": ip,
                "risk_score": score,
                "threat": top_threat
            })

        risk = pd.DataFrame(
            risk_rows
        )

        risk = risk.sort_values(
            by="risk_score",
            ascending=False
        )

        logger.info(
            f"Risk scores computed for {len(risk)} malicious IPs"
        )

    risk.to_csv(
        "datasets/risk_scores.csv",
        index=False
    )

    print("\nTop Risk Scores:")
    print(risk.head(10))

except Exception as e:

    logger.error(
        f"Error computing risk scores: {str(e)}"
    )

    pd.DataFrame(
        columns=[
            "ip",
            "risk_score",
            "threat"
        ]
    ).to_csv(
        "datasets/risk_scores.csv",
        index=False
    )

    raise