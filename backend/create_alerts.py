import pandas as pd
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

try:

    df = pd.read_csv(
        "datasets/parsed_logs.csv"
    )

    if df.empty:
        logger.warning("No logs found")
        exit()

    threats = []

    for _, row in df.iterrows():

        url = str(
            row["url"]
        ).lower()

        agent = str(
            row["user_agent"]
        ).lower()

        status = int(
            row["status"]
        )

        threat = "Normal"

        # -------------------------
        # Tool-based detections first
        # -------------------------

        if "sqlmap" in agent:
            threat = "SQL Injection"

        elif "hydra" in agent:
            threat = "Credential Stuffing"

        elif "masscan" in agent:
            threat = "Port Scan"

        # -------------------------
        # URL-based detections
        # -------------------------

        elif "wp-admin" in url:
            threat = "Recon Activity"

        elif "administrator" in url:
            threat = "Recon Activity"

        elif "phpmyadmin" in url:
            threat = "Recon Activity"

        elif "server-status" in url:
            threat = "Recon Activity"

        elif "or 1=1" in url:
            threat = "SQL Injection"

        elif "union select" in url:
            threat = "SQL Injection"

        elif "../" in url:
            threat = "Directory Traversal"

        elif "<script>" in url:
            threat = "XSS"

        elif "cmd=" in url:
            threat = "Command Injection"

        # -------------------------
        # Status-based detections
        # -------------------------

        elif status == [401,403]:
            threat = "Brute Force"
        elif "/etc/passwd" in url:
            threat = "Directory Traversal"
        elif "powershell" in url:
            threat = "Command Injection"
        elif "wget" in url:
            threat = "Command Injection"

        threats.append(
            threat
        )

    df["threat"] = threats

    df.to_csv(
        "datasets/security_alerts.csv",
        index=False
    )

    logger.info(
        f"Generated {len(df)} alerts"
    )

    print("\nThreat Distribution:")
    print(
        df["threat"].value_counts()
    )

    print(
        "\nSecurity alerts generated successfully"
    )

except Exception as e:

    logger.error(
        f"Create Alerts Error: {str(e)}"
    )

    raise