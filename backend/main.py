# backend/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uuid, json, os, time, threading

# --- Paths ---
BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # project root (supervisor_ai/)
HELP_FILE = os.path.join(BASE_DIR, "help_requests.json")
KB_FILE = os.path.join(BASE_DIR, "knowledge_base.json")

# --- Ensure files exist with defaults ---
def ensure_file(path: str, default):
    if not os.path.exists(path):
        with open(path, "w") as f:
            json.dump(default, f, indent=2)

ensure_file(HELP_FILE, [])
ensure_file(KB_FILE, {})

# --- Simple thread lock to reduce race conditions during file I/O ---
file_lock = threading.Lock()

# --- Helpers ---
def read_json(path: str):
    with file_lock:
        with open(path, "r") as f:
            return json.load(f)

def write_json(path: str, data):
    with file_lock:
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

# --- FastAPI app ---
app = FastAPI(title="Human-in-the-Loop Backend")

# --- Pydantic models ---
class HelpRequestIn(BaseModel):
    question: str
    caller_id: Optional[str] = "simulated_caller"

class SupervisorAnswer(BaseModel):
    request_id: str
    answer: str

# --- Endpoints ---
@app.post("/help-request")
def create_help_request(req: HelpRequestIn):
    """Create a new help request and persist it to help_requests.json"""
    requests = read_json(HELP_FILE)
    new_req = {
        "id": str(uuid.uuid4()),
        "question": req.question,
        "caller_id": req.caller_id,
        "status": "pending",
        "created_at": int(time.time()),
        "answer": None
    }
    requests.append(new_req)
    write_json(HELP_FILE, requests)

    # Simulated supervisor notification (console)
    print(f"[SUPERVISOR NOTIFY] Need help answering: \"{req.question}\" (request_id={new_req['id']})")

    return {"message": "created", "request": new_req}

@app.get("/help-requests", response_model=List[Dict[str, Any]])
def list_help_requests(status: Optional[str] = None):
    """
    Return all help requests.
    Optional query param `status` to filter: pending / resolved / unresolved
    """
    requests = read_json(HELP_FILE)
    if status:
        requests = [r for r in requests if r.get("status") == status]
    return requests

@app.post("/resolve-request")
def resolve_request(payload: SupervisorAnswer):
    """
    Supervisor resolves a pending request.
    - Marks request as resolved
    - Updates knowledge base mapping question -> answer
    - Simulates AI follow-up (console)
    """
    requests = read_json(HELP_FILE)
    target = None
    for r in requests:
        if r["id"] == payload.request_id:
            target = r
            break

    if target is None:
        raise HTTPException(status_code=404, detail="request not found")

    if target["status"] != "pending":
        raise HTTPException(status_code=400, detail="request not pending or already resolved")

    # update request
    target["status"] = "resolved"
    target["answer"] = payload.answer
    target["resolved_at"] = int(time.time())

    # persist requests
    write_json(HELP_FILE, requests)

    # update knowledge base (map question -> answer)
    kb = read_json(KB_FILE)
    kb[target["question"]] = payload.answer
    write_json(KB_FILE, kb)

    # Simulate AI follow-up to caller
    print(f"[AI FOLLOW-UP] To {target['caller_id']}: \"{payload.answer}\" (request_id={target['id']})")

    return {"message": "resolved", "request": target}

@app.get("/knowledge")
def get_knowledge():
    """Return the knowledge base (question -> answer map)"""
    return read_json(KB_FILE)
