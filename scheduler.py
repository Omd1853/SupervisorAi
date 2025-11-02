# scheduler.py
import json
import os
import time

# --- Configuration ---
HELP_FILE = os.path.join(os.path.dirname(__file__), "help_requests.json")
TIMEOUT_SECONDS = 10 * 60  # 10 minutes

# --- Helpers ---
def read_json(path):
    with open(path, "r") as f:
        return json.load(f)

def write_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

# --- Main Timeout Handler ---
def mark_unresolved_requests():
    if not os.path.exists(HELP_FILE):
        print("No help_requests.json found.")
        return

    data = read_json(HELP_FILE)
    now = int(time.time())
    changed = False

    for req in data:
        if req["status"] == "pending":
            age = now - req.get("created_at", now)
            if age > TIMEOUT_SECONDS:
                req["status"] = "unresolved"
                req["resolved_at"] = now
                changed = True
                print(f"[TIMEOUT] Request {req['id']} marked unresolved (age={age}s)")

    if changed:
        write_json(HELP_FILE, data)
        print("[INFO] Timeout updates saved.")
    else:
        print("[INFO] No pending requests exceeded timeout.")

if __name__ == "__main__":
    print("=== Running Timeout Checker ===")
    mark_unresolved_requests()
    print("=== Done ===")
