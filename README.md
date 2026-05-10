# 🔬 Scientific Literature Synthesis Tool
### AI-powered regulatory toxicology literature synthesis | Built by Neel Kamal

Paste scientific abstracts → Claude AI extracts structured, traceable insights in seconds.

## What it does
- Synthesizes 1–5 scientific abstracts into a structured report
- Extracts key findings, mechanisms, dose data, risk signals, and regulatory relevance
- Every point traceable back to [Source N]
- Built for regulatory toxicology workflows

## Tech Stack
- Python + Flask (backend)
- Claude AI API (Anthropic)
- HTML/CSS/JavaScript (frontend)

## Run locally
```bash
pip3 install flask anthropic
export ANTHROPIC_API_KEY="your-key"
python3 app.py
```
Open http://127.0.0.1:5000


## Screenshot
![App Screenshot](static/screenshot.png)
