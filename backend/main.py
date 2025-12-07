"""FastAPI main application for LLM Battlefield."""

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import get_config

app = FastAPI(
    title="LLM Battlefield API",
    description="Compare responses from multiple LLMs",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Results file path
RESULTS_FILE = Path(__file__).parent / "results.json"


def load_results() -> dict:
    """Load results from JSON file."""
    if RESULTS_FILE.exists():
        with open(RESULTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


@app.get("/api/config")
async def get_configuration():
    """Get the current configuration (models and questions)."""
    config = get_config()
    return {
        "models": [m.model_dump() for m in config.models],
        "questions": [q.model_dump() for q in config.questions]
    }


@app.get("/api/results")
async def get_all_results():
    """Get all pre-generated results."""
    return load_results()


@app.get("/api/results/{question_id}")
async def get_question_results(question_id: str):
    """Get results for a specific question."""
    results = load_results()
    if question_id in results:
        return {"question_id": question_id, "results": results[question_id]}
    return {"question_id": question_id, "results": []}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
