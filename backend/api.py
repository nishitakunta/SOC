from fastapi import FastAPI, HTTPException
import sqlite3
import os
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

DB_PATH = "database/security.db"

def validate_ip(ip: str) -> bool:
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    return all(0 <= int(part) <= 255 for part in ip.split('.'))

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/health")
def health():

    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("SELECT 1")
        conn.close()

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:

        raise HTTPException(
            500,
            "database unavailable"
        )
def health_check():
    return {"status": "healthy"}

@app.post("/block/{ip}")
def block_ip(ip: str):

    if not validate_ip(ip):
        raise HTTPException(400, f"Invalid IP: {ip}")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO incidents(
        ip,
        risk_score,
        priority,
        action,
        status
    )
    VALUES (?, ?, ?, ?, ?)

    ON CONFLICT(ip)

    DO UPDATE SET
        action='BLOCK',
        status='OPEN',
        updated_at=CURRENT_TIMESTAMP
    """,
    (
        ip,
        99,
        "Critical",
        "BLOCK",
        "OPEN"
    ))

    cursor.execute("""
    INSERT OR REPLACE INTO blocked_ips(ip)
    VALUES(?)
    """,
    (ip,))

    conn.commit()
    conn.close()

    return {
        "message":"blocked",
        "ip":ip
    }

@app.post("/unblock/{ip}")
def unblock_ip(ip: str):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE incidents
    SET
        action='MONITOR',
        status='RESOLVED',
        updated_at=CURRENT_TIMESTAMP
    WHERE ip=?
    """,
    (ip,))

    cursor.execute("""
    DELETE FROM blocked_ips
    WHERE ip=?
    """,
    (ip,))

    conn.commit()
    conn.close()

    return {
        "message":"unblocked",
        "ip":ip
    }

@app.get("/blocked")
def get_blocked_ips():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT ip FROM incidents WHERE action = 'BLOCK'")
    rows = cursor.fetchall()
    conn.close()
    
    blocked = [row["ip"] for row in rows]
    return {"blocked_ips": blocked, "count": len(blocked)}