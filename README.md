# AI-Based Car Fault Diagnosis System

An AI-powered vehicle symptom checker that predicts likely mechanical faults from symptoms entered by the user.

## What it does
- Diagnoses car issues from symptoms in the CLI or web app
- Trains three machine learning models on synthetic symptom data
- Shows a likely fault, confidence score, and alternative faults
- Supports fuzzy matching for custom symptom descriptions

## Project structure
```text
1.py                 Quick CLI entry point
main.py              CLI menu app
app.py               Flask web app
dataset.py           Synthetic dataset generator
train_model.py       Model training and saving
predict.py           Inference and diagnosis logic
utils.py             CLI helpers and fuzzy matching
templates/index.html Web chat UI
static/              Front-end styles and JavaScript
models/              Saved model files
data/                Generated datasets
```

## Run the app
### CLI
```powershell
python 1.py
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
