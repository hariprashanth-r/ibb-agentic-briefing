# Intelligent Banker Book (IBB)

An agentic AI system that orchestrates LLM tool-calling across multiple
data sources to generate personalized pre-call banker briefings.

## Architecture
Deterministic router → parallel tool fetch → aggregator → deterministic
fact sheet → LLM narrative (Gemini 2.5 Flash) → numeric verifier gate.

Core principle: the LLM never originates a number. All facts are rendered
deterministically; the model only adds the narrative layer, and a verifier
checks every output number against source before display.

## Stack
Google ADK · Gemini 2.5 Flash · Vertex AI Agent Engine · pytest

## Setup
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then add your GOOGLE_API_KEY
python bank_db.py       # build synthetic data
python agent.py         # run a briefing

## Testing
pytest                  # unit + tool tests
python evals/run_all.py # full eval suite (fake mode)

## Note
Uses synthetic data only. No real customer data is included or committed.
Also create .env.example — a template that's safe to commit, showing the shape without the secret:
GOOGLE_API_KEY=your-key-here
This is the professional pattern: .env.example is committed (shows what's needed), .env is ignored (holds the actual secret).
