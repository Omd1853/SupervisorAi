# 🧠 Human-in-the-Loop AI Supervisor

This project implements a Human-in-the-Loop AI system where an AI receptionist answers known queries, escalates unknown ones to a human supervisor, learns from the responses, and updates its knowledge base automatically.

Built with **Python (FastAPI + Streamlit)** and a **LiveKit SDK placeholder** for future real-time voice integration.

---

## ⚙️ Setup Instructions

```bash
git clone <your_repo_url>
cd supervisorAIAgent
python -m venv .venv
.venv\Scripts\Activate.ps1        # or source .venv/bin/activate
pip install -r requirements.txt


## REquirements.txt
fastapi
uvicorn
streamlit
requests
livekit-api

## RUn

# Start Backend
uvicorn backend.main:app --reload

#Start Supervisor UI
streamlit run supervisor_ui.py

#Run AI Agent
python ai_agent.py

#LiveKit Integration
python livekit_agent.py

#Timeout Handler
python scheduler.py
