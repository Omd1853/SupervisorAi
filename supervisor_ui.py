# supervisor_ui.py
import streamlit as st
import requests

API_BASE = "http://127.0.0.1:8000"

st.set_page_config(page_title="Supervisor Panel", layout="centered")
st.title("👩‍💼 Human-in-the-Loop Supervisor Panel")

# --- Fetch Data ---
def fetch_requests():
    try:
        res = requests.get(f"{API_BASE}/help-requests")
        if res.status_code == 200:
            return res.json()
        else:
            st.error(f"Error fetching help requests: {res.text}")
            return []
    except Exception as e:
        st.error(f"Backend unreachable: {e}")
        return []

def submit_answer(request_id: str, answer: str):
    try:
        res = requests.post(f"{API_BASE}/resolve-request", json={
            "request_id": request_id,
            "answer": answer
        })
        if res.status_code == 200:
            st.success("✅ Answer submitted and learned successfully!")
        else:
            st.error(f"❌ Failed: {res.text}")
    except Exception as e:
        st.error(f"Error submitting: {e}")

# --- Main UI ---
st.sidebar.header("Controls")
if st.sidebar.button("🔄 Refresh"):
    st.rerun()

requests_data = fetch_requests()

if not requests_data:
    st.info("No help requests yet.")
else:
    pending = [r for r in requests_data if r["status"] == "pending"]
    resolved = [r for r in requests_data if r["status"] == "resolved"]

    st.header("🕒 Pending Requests")
    if not pending:
        st.write("No pending requests.")
    else:
        for req in pending:
            with st.expander(f"❓ {req['question']}"):
                st.write(f"**Request ID:** `{req['id']}`")
                st.write(f"**Caller ID:** {req['caller_id']}`")
                answer = st.text_area("Type your answer:", key=req["id"])
                if st.button(f"Submit Answer ({req['id']})"):
                    if answer.strip():
                        submit_answer(req["id"], answer.strip())
                        st.rerun()
                    else:
                        st.warning("Please enter an answer before submitting.")

    st.header("✅ Resolved Requests")
    if not resolved:
        st.write("No resolved requests yet.")
    else:
        for req in resolved:
            st.markdown(f"**Q:** {req['question']}")
            st.markdown(f"**A:** {req.get('answer', 'N/A')}")
            st.markdown("---")
