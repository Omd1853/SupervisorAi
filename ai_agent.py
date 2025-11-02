# ai_agent.py
import requests
import json
import os

# --- Configuration ---
API_BASE = "http://127.0.0.1:8000"  # backend URL
KB_PATH = os.path.join(os.path.dirname(__file__), "knowledge_base.json")

# --- Load knowledge base ---
def load_kb():
    if not os.path.exists(KB_PATH):
        with open(KB_PATH, "w") as f:
            json.dump({}, f)
    with open(KB_PATH, "r") as f:
        return json.load(f)

# --- Simulate AI call handling ---
def handle_customer_query(question: str, caller_id: str = "caller_1"):
    kb = load_kb()

    # check if AI already knows the answer
    if question in kb:
        print(f"AI: (from KB) {kb[question]}")
        return

    # unknown → escalate to supervisor
    print("AI: Let me check with my supervisor and get back to you.")

    payload = {"question": question, "caller_id": caller_id}
    try:
        response = requests.post(f"{API_BASE}/help-request", json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"AI: Help request created successfully (id={data['request']['id']})")
        else:
            print(f"AI: Failed to create help request → {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"AI: Backend unreachable → {e}")

# --- Entry point ---
if __name__ == "__main__":
    print("=== Simulated AI Agent ===")
    print("Type a customer question and press Enter.\n")
    q = input("Customer: ").strip()

    if q:
        handle_customer_query(q)
    else:
        print("No question entered. Exiting.")
