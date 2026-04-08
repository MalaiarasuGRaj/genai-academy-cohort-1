import os
from dotenv import load_dotenv

# Load .env FIRST before anything else imports os.environ
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agents.orchestrator import Orchestrator
from services.db_service import db

app = FastAPI(title="AI Chief of Staff API", version="1.0.0")

# Allow Streamlit frontend and any localhost origin to call the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = Orchestrator()

class QueryRequest(BaseModel):
    query: str

@app.get("/health")
def health_check():
    """Quick health check endpoint."""
    gemini_configured = bool(os.environ.get("GEMINI_API_KEY"))
    token_exists = os.path.exists(os.path.join(os.path.dirname(__file__), "token.json"))
    return {
        "status": "ok",
        "gemini_configured": gemini_configured,
        "google_oauth_token_exists": token_exists,
    }

@app.post("/query")
def process_query(request: QueryRequest):
    if not request.query or not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    # Capture logs created DURING this execution
    pre_execution_log_count = len(db.get_logs())
    
    response = orchestrator.process_query(request.query)
    
    all_logs = db.get_logs()
    # Return only the logs from this session
    response["execution_log"] = all_logs[pre_execution_log_count:]

    return response

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

@app.get("/tasks")
def get_tasks():
    return db.get_tasks()

@app.get("/events")
def get_events():
    return db.get_events()

@app.get("/logs")
def get_logs():
    return db.get_logs()

@app.get("/notes")
def get_notes():
    return db.get_notes()

@app.post("/clear-history")
def clear_history():
    if db.clear_history():
        return {"status": "success", "message": "History cleared"}
    raise HTTPException(status_code=500, detail="Failed to clear history")
