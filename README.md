# AI Chief of Staff

This is a multi-agent AI web application that acts as a Chief of Staff, breaking down user instructions into actionable tasks, scheduled calendar events, and notes.

## Project Structure

- `/backend`: The core engine powered by FastAPI.
  - `/agents`: The sub-agents (Orchestrator, Task, Schedule, Notes, Execution)
  - `/tools`: The wrapper functions for mock Google API calls.
  - `/services`: DB and Logging services using SQLite.
- `/frontend`: A Streamlit web application that serves as the UI.

## Getting Started

### Prerequisites

Ensure you have Python 3.10+ installed.

### 1. Start the Backend (FastAPI)

Open a terminal and run the following commands:

```bash
cd backend
pip install -r requirements.txt

# Start the uvicorn server
python -m uvicorn main:app --reload --port 8000
```
*Optional*: Export `GEMINI_API_KEY` before running uvicorn to use live generated outputs. If no key is present, the app safely falls back to mock generated responses for demonstration.

```bash
# Windows (PowerShell)
$env:GEMINI_API_KEY="your_api_key_here"
```

### 2. Start the Frontend (Streamlit)

Open a second terminal and run:

```bash
cd frontend
pip install -r requirements.txt

# Start the Streamlit app
streamlit run app.py
```

### 3. Usage

1. Open your browser to `http://localhost:8501`.
2. Enter a request, e.g., "Plan my product launch next Friday".
3. Wait for the Orchestrator to break it down, assign tasks to agents, and execute them.
4. View the generated Tasks, Events, Notes, and the detailed Execution Trace.
