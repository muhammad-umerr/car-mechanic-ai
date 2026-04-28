# Web Setup

This project includes a Flask chatbot UI for car fault diagnosis.

## Requirements
- Python 3.13+ with `pip`
- A local virtual environment in `.venv`

## Start the web app
```powershell
.\run_web.ps1
```

## Manual start
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.web.app
```

## UI features
- Minimal chat-style layout
- Theme toggle
- Symptom picker modal
- Live diagnosis from selected symptoms

## API endpoints
- `GET /api/symptoms`
- `POST /api/chat`
- `POST /api/diagnose`
- `POST /api/suggest-symptoms`
- `POST /api/match-custom`

## Tip
If the web app fails to start, delete `.venv` and run `run_web.ps1` again so it can rebuild the environment.
