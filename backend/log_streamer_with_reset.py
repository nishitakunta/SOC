#!/usr/bin/env python
"""
AI-SOC Log Streamer with Auto-Reset
Generates synthetic nginx logs and automatically resets after log limit
"""

import random
import time
from datetime import datetime
import os
import logging
import sqlite3

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/log_streamer.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# CONFIGURATION
LOG_FILE = "logs/nginx_access.log"
MAX_LOG_SIZE_MB = 50  # Auto-reset when log exceeds 50MB (set to 0 to disable)
MAX_LOGS_PER_CYCLE = 1000000  # Auto-reset after 1M logs (set to 0 to disable)

try:
    os.makedirs("logs", exist_ok=True)

    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w") as f:
            pass
        logger.info("Created nginx_access.log")

    normal_urls = [
        "/", "/home", "/products", "/profile", "/dashboard",
        "/checkout", "/cart", "/contact", "/search"
    ]

    attack_urls = [
        "/wp-admin", "/administrator", "/search?q=' OR 1=1--",
        "/index.php?page=../../../../etc/passwd", "/login"
    ]

    normal_agents = ["Mozilla/5.0", "Chrome/136", "Edge/135", "Safari/18"]
    attack_agents = ["sqlmap/1.8", "curl/8.0", "python-requests/2.31"]

    logger.info("Log streamer started")
    logger.info(f"Max log size: {MAX_LOG_SIZE_MB}MB" if MAX_LOG_SIZE_MB else "No max size limit")
    logger.info(f"Max logs per cycle: {MAX_LOGS_PER_CYCLE}" if MAX_LOGS_PER_CYCLE else "No max logs limit")
    
    log_count = 0

    while True:
        # Check if reset is needed
        should_reset = False
        
        if MAX_LOG_SIZE_MB > 0 and os.path.exists(LOG_FILE):
            size_mb = os.path.getsize(LOG_FILE) / (1024 * 1024)
            if size_mb >= MAX_LOG_SIZE_MB:
                logger.warning(f"Log size reached {size_mb:.2f}MB - triggering reset")
                should_reset = True
        
        if MAX_LOGS_PER_CYCLE > 0 and log_count >= MAX_LOGS_PER_CYCLE:
            logger.warning(f"Log count reached {log_count} - triggering reset")
            should_reset = True
        
        if should_reset:
            logger.info("🔄 Auto-reset: Clearing logs and database...")
            
            # Clear log file
            with open(LOG_FILE, "w") as f:
                pass
            
            # Clear database
            try:
                conn = sqlite3.connect("database/security.db")
                cursor = conn.cursor()
                cursor.execute("DELETE FROM incidents")
                cursor.execute("DELETE FROM blocked_ips")
                conn.commit()
                conn.close()
                logger.info("✅ Reset complete - ready for new demo cycle")
            except Exception as e:
                logger.error(f"Error resetting database: {str(e)}")
            
            log_count = 0
            print("\n" + "="*60)
            print("🔄 AUTO-RESET TRIGGERED")
            print("   Log file cleared | Database reset")
            print("   Starting new demo cycle...")
            print("="*60 + "\n")
            continue

        # Generate log entry
        attack = random.random() < 0.2

        if attack:
            ip = f"{random.randint(40,99)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
            url = random.choice(attack_urls)
            status = random.choice([401, 403, 404, 500])
            agent = random.choice(attack_agents)
        else:
            ip = f"10.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
            url = random.choice(normal_urls)
            status = random.choice([200, 200, 200, 200, 302])
            agent = random.choice(normal_agents)

        line = (
            f'{ip} - - '
            f'[{datetime.now().strftime("%d/%b/%Y:%H:%M:%S +0530")}] '
            f'"GET {url} HTTP/1.1" '
            f'{status} 1234 "-" '
            f'"{agent}"\n'
        )

        with open(LOG_FILE, "a") as f:
            f.write(line)

        print(line.strip())
        log_count += 1

        time.sleep(0.2)

except KeyboardInterrupt:
    logger.info("Log streamer stopped by user")
    print("\n👋 Goodbye!")

except Exception as e:
    logger.error(f"Error in log streamer: {str(e)}")
    raise
