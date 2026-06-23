import random
import time
from datetime import datetime
import os
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/log_streamer.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

os.makedirs("logs", exist_ok=True)

LOG_FILE = "logs/nginx_access.log"

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w"):
        pass

normal_urls = [
    "/",
    "/home",
    "/products",
    "/profile",
    "/dashboard",
    "/checkout",
    "/cart",
    "/contact",
    "/search",
    "/about",
    "/pricing",
    "/services"
]

normal_agents = [
    "Mozilla/5.0",
    "Chrome/136",
    "Edge/135",
    "Safari/18",
    "Firefox/139"
]

# Persistent normal users
normal_users = []

for _ in range(300):
    normal_users.append(
        f"10.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
    )

# Persistent attackers
recon_attackers = []
sql_attackers = []
bruteforce_attackers = []
traversal_attackers = []

for _ in range(30):
    recon_attackers.append(
        f"45.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
    )

for _ in range(25):
    sql_attackers.append(
        f"66.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
    )

for _ in range(25):
    bruteforce_attackers.append(
        f"78.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
    )

for _ in range(25):
    traversal_attackers.append(
        f"92.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
    )

recon_urls = [
    "/wp-admin",
    "/administrator",
    "/admin",
    "/phpmyadmin",
    "/server-status"
]

sql_urls = [
    "/search?q=' OR 1=1--",
    "/product?id=1 UNION SELECT password",
    "/login?user=admin'--",
    "/search?q=UNION SELECT"
]

traversal_urls = [
    "/index.php?page=../../../../etc/passwd",
    "/../../../../windows/system32",
    "/download?file=../../../secret.txt"
]

xss_urls = [
"/search?q=<script>alert(1)</script>"
]

cmd_urls = [
"/ping?cmd=whoami"
]

logger.info("Advanced SOC log streamer started")

while True:

    event_type = random.choices(
        [
            "normal",
            "recon",
            "sql",
            "bruteforce",
            "traversal"
        ],
        weights=[
        94,
        2,
        1,
        2,
        1
        ]
    )[0]

    if event_type == "normal":

        ip = random.choice(normal_users)

        url = random.choice(normal_urls)

        status = random.choice([
            200,200,200,200,200,302
        ])

        agent = random.choice(normal_agents)

    elif event_type == "recon":

        ip = random.choice(recon_attackers)

        url = random.choice(recon_urls)

        status = random.choice([
            403,
            404,
            401
        ])

        agent = "masscan/1.3"

    elif event_type == "sql":

        ip = random.choice(sql_attackers)

        url = random.choice(sql_urls)

        status = random.choice([
            500,
            403,
            401
        ])

        agent = "sqlmap/1.8"

    elif event_type == "bruteforce":

        ip = random.choice(bruteforce_attackers)

        url = "/login"

        status = 401

        agent = "hydra/9.5"

    else:

        ip = random.choice(traversal_attackers)

        url = random.choice(traversal_urls)

        status = random.choice([
            403,
            404,
            500
        ])

        agent = "curl/8.0"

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

    time.sleep(0.5)