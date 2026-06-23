# AI-SOC

An AI-powered Security Operations Center (SOC) simulation platform built using:

- Python
- Streamlit
- FastAPI
- SQLite
- Scikit-Learn

## Features

- Real-time log generation
- Threat detection
- Risk scoring
- Anomaly detection
- Incident management
- IP blocking and monitoring
- SOC dashboard

## Project Structure

```text
AI-SOC/
│
├── backend/
├── dashboard/
├── database/
├── datasets/
├── logs/
├── presentation/
└── requirements.txt
```

## Installation

```bash
git clone <repo-url>
cd AI-SOC

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
```

## Start Services

### Terminal 1

```bash
python backend/log_streamer.py
```

### Terminal 2

```bash
python backend/soc_engine.py
```

### Terminal 3

```bash
streamlit run dashboard/app.py
```

### Terminal 4 (Optional)

```bash
uvicorn backend.api:app --reload
```

## Dashboard

Open:

```
http://localhost:8501
```

## Technologies

- Streamlit
- FastAPI
- SQLite
- Pandas
- Scikit-Learn