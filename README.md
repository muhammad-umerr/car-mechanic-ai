# AI-Based Car Fault Diagnosis System

An AI-powered vehicle symptom checker that predicts likely mechanical faults from symptoms entered by the user.

## What it does
- Diagnoses car issues from symptoms in the CLI or web app
- Trains three machine learning models on synthetic symptom data
- Shows a likely fault, confidence score, and alternative faults
- Supports fuzzy matching for custom symptom descriptions

## Project structure
```text
launcher.py          Root CLI launcher
src/cli/main.py      CLI menu app
src/web/app.py       Flask web app
src/core/dataset.py  Synthetic dataset generator
src/core/train_model.py Model training and saving
src/core/predict.py  Inference and diagnosis logic
src/core/utils.py    CLI helpers and fuzzy matching
templates/index.html Web chat UI
static/              Front-end styles and JavaScript
models/              Saved model files
data/                Generated datasets
```

## Run the app
### CLI
```powershell
python launcher.py
```

### Web app
```powershell
.\run_web.ps1
```

## Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Notes
- The project uses generated symptom data, so model output is for demonstration only.
- For real repairs, always confirm results with a qualified mechanic.
