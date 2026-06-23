import subprocess
import sys
import time
import os
import logging
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/soc_engine.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def initialize_environment():
    """Initialize directories and files needed for the pipeline"""
    try:
        # Create directories
        os.makedirs("logs", exist_ok=True)
        os.makedirs("datasets", exist_ok=True)
        os.makedirs("database", exist_ok=True)

        # Initialize log file if not exists
        if not os.path.exists("logs/nginx_access.log"):
            with open("logs/nginx_access.log", "w") as f:
                pass
            logger.info("Created empty log file")

        # Initialize CSV files if not exist
        csv_files = {
            "datasets/parsed_logs.csv": [],
            "datasets/security_alerts.csv": [],
            "datasets/risk_scores.csv": [],
            "datasets/anomalies.csv": [],
            "datasets/final_risk_scores.csv": []
        }

        for csv_file, _ in csv_files.items():
            if not os.path.exists(csv_file):
                pd.DataFrame().to_csv(csv_file, index=False)
                logger.info(f"Created empty {csv_file}")

        logger.info("Environment initialized successfully")

    except Exception as e:
        logger.error(f"Error initializing environment: {str(e)}")
        raise

def run_pipeline():
    """Execute the security operations pipeline"""
    python = sys.executable

    pipeline_steps = [
        ("log_parser", "backend/log_parser.py"),
        ("create_alerts", "backend/create_alerts.py"),
        ("risk_scoring", "backend/risk_scoring.py"),
        ("anomaly_detector", "backend/anomaly_detector.py"),
        ("risk_engine", "backend/risk_engine.py"),
        ("response_engine", "backend/response_engine.py"),
    ]

    for step_name, script_path in pipeline_steps:
        try:
            logger.info(f"Running {step_name}...")
            subprocess.run(
                [python, script_path],
                check=True,
                capture_output=True,
                text=True
            )
            logger.info(f"✓ {step_name} completed successfully")

        except subprocess.CalledProcessError as e:
            logger.error(f"✗ {step_name} failed with error: {e.stderr}")
            # Continue to next step instead of crashing
            continue

        except Exception as e:
            logger.error(f"✗ Unexpected error in {step_name}: {str(e)}")
            continue

    logger.info("Pipeline cycle completed")

if __name__ == "__main__":
    try:
        logger.info("=" * 50)
        logger.info("SOC Engine Started...")
        logger.info("=" * 50)

        # Initialize database first
        logger.info("Initializing database...")
        subprocess.run(
            [sys.executable, "database/init_db.py"],
            check=True,
            capture_output=True
        )

        # Initialize environment
        initialize_environment()

        # Run pipeline continuously
        cycle = 0
        while True:
            cycle += 1
            logger.info(f"\n--- Pipeline Cycle {cycle} ---")
            run_pipeline()
            logger.info("Waiting 10 seconds before next cycle...")
            time.sleep(10)

    except KeyboardInterrupt:
        logger.info("SOC Engine stopped by user")
        sys.exit(0)

    except Exception as e:
        logger.critical(f"Critical error in SOC Engine: {str(e)}")
        sys.exit(1)