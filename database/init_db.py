import sqlite3
import logging
import os

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

try:

    os.makedirs(
        "database",
        exist_ok=True
    )

    conn = sqlite3.connect(
        "database/security.db"
    )

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incidents(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ip TEXT UNIQUE,
        threat TEXT,
        risk_score INTEGER,
        priority TEXT,
        action TEXT,
        status TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS blocked_ips(
        ip TEXT PRIMARY KEY,
        added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_priority
    ON incidents(priority)
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_action
    ON incidents(action)
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_status
    ON incidents(status)
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    action TEXT,
    target TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

    logger.info(
        "Database initialized successfully"
    )

except Exception as e:

    logger.error(str(e))
    raise