import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    df = pd.read_csv("datasets/parsed_logs.csv")

    if df.empty:
        logger.warning("No logs to analyze for threats")
        print("=== THREAT DETECTION RESULTS ===\n")
        print("No threats detected - no logs available\n")
    else:
        logger.info(f"Analyzing {len(df)} log entries for threats")
        print("=== THREAT DETECTION RESULTS ===\n")

        threat_count = 0

        for _, row in df.iterrows():

            url = str(row["url"]).lower()

            if "or 1=1" in url or "union select" in url:
                print(f"[SQL Injection] {row['ip']} -> {row['url']}")
                threat_count += 1

            if "../" in url:
                print(f"[Directory Traversal] {row['ip']} -> {row['url']}")
                threat_count += 1

            if "wp-admin" in url or "administrator" in url:
                print(f"[Recon Activity] {row['ip']} -> {row['url']}")
                threat_count += 1

            if str(row["user_agent"]).startswith("sqlmap"):
                print(f"[Attack Tool] {row['ip']} -> sqlmap")
                threat_count += 1

            if row["status"] == 401:
                print(f"[Failed Login] {row['ip']} -> {row['url']}")
                threat_count += 1

        logger.info(f"Total threats detected: {threat_count}")
        print(f"\nTotal threats detected: {threat_count}\n")

except FileNotFoundError as e:
    logger.error(f"Log file not found: {str(e)}")
    print("Error: Parsed logs file not found")

except Exception as e:
    logger.error(f"Error detecting threats: {str(e)}")
    raise