import re
import pandas as pd
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    if not os.path.exists("logs/nginx_access.log"):
        logger.warning("Log file not found, creating empty file")
        os.makedirs("logs", exist_ok=True)
        with open("logs/nginx_access.log", "w") as f:
            pass

    pattern = re.compile(
        r'(\S+) - - \[(.*?)\] '
        r'"(\S+) (.*?) HTTP.*?" '
        r'(\d+) (\d+) ".*?" "(.*?)"'
    )

    rows = []

    with open("logs/nginx_access.log", "r") as f:   
        lines = f.readlines()[-500:]

    for line in lines:

            match = pattern.search(line)

            if match:

                rows.append({
                    "ip": match.group(1),
                    "timestamp": match.group(2),
                    "method": match.group(3),
                    "url": match.group(4),
                    "status": int(match.group(5)),
                    "bytes": int(match.group(6)),
                    "user_agent": match.group(7)
                })

    df = pd.DataFrame(rows)

    if df.empty:
        logger.warning("No logs parsed, saving empty dataframe")

    df.to_csv(
        "datasets/parsed_logs.csv",
        index=False
    )

    logger.info(f"Parsed {len(df)} log entries")
    print(df.head())

except Exception as e:
    logger.error(f"Error parsing logs: {str(e)}")
    # Create empty CSV to prevent downstream errors
    pd.DataFrame().to_csv("datasets/parsed_logs.csv", index=False)
    raise