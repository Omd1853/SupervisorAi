# livekit_agent.py
"""
Minimal LiveKit + Backend integration demo.
This simulates an AI agent receiving a 'call' event via LiveKit
and escalating to the backend (same as ai_agent.py).
"""

import asyncio
import os
import json
import requests
from livekit import api as lk_api
 # LiveKit Python SDK

# --- Config ---
API_BASE = "http://127.0.0.1:8000"  # your backend FastAPI
KB_PATH = os.path.join(os.path.dirname(__file__), "knowledge_base.json")

# Replace these with your LiveKit credentials (for demo you can use local server creds)
LIVEKIT_URL = os.getenv("LIVEKIT_URL", "wss://your-livekit-server-url")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY", "devkey")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET", "secret")

# --- Helper functions ---
def load_kb():
    if not os.path.exists(KB_PATH):
        with open(KB_PATH, "w") as f:
            json.dump({}, f)
    with open(KB_PATH, "r") as f:
        return json.load(f)

def escalate_to_backend(question: str, caller_id: str = "caller_livekit"):
    """Send unknown question to backend help-request endpoint."""
    payload = {"question": question, "caller_id": caller_id}
    try:
        r = requests.post(f"{API_BASE}/help-request", json=payload)
        if r.status_code == 200:
            print(f"[LIVEKIT AGENT] Escalated help request for '{question}'")
        else:
            print(f"[LIVEKIT AGENT] Backend error → {r.text}")
    except requests.exceptions.RequestException as e:
        print(f"[LIVEKIT AGENT] Could not reach backend → {e}")

# --- Simulated AI logic ---
def handle_incoming_question(question: str):
    kb = load_kb()
    if question in kb:
        print(f"[AI AGENT] (from KB): {kb[question]}")
    else:
        print(f"[AI AGENT] Unknown → escalating via backend")
        escalate_to_backend(question)

# --- Simulated LiveKit event loop ---
async def main():
    print("=== Starting LiveKit AI Agent Simulation ===")

    # Initialize LiveKit API client (for demo: just list rooms)
    lk = lk_api.LiveKitAPI(LIVEKIT_API_KEY, LIVEKIT_API_SECRET, LIVEKIT_URL)

    try:
        rooms = await lk.rooms.list()
        print(f"[LIVEKIT] Connected successfully. Found {len(rooms)} active rooms.")
    except Exception as e:
        print(f"[LIVEKIT] Could not connect: {e}")

    # Simulate a customer "call" event (manual input)
    question = input("Simulated LiveKit caller says: ").strip()
    handle_incoming_question(question)

if __name__ == "__main__":
    asyncio.run(main())
