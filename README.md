# Tamil Nadu Police Service Request & Knowledge Assistant

**Intern Name:** SANDHIYA  
**Project Coordinator:** PRAVEEN A  
**Organization:** Career Solutions, Chennai  
**Deliverable:** Working Real-Time Pilot Application & Technical Project Report  

---

## Project Overview

An internal web application pilot for Tamil Nadu Police station staff and coordinators to record non-emergency administrative public service requests (`document_request`, `permission_request`, `general_enquiry`) in **English (`en`)** and **Tamil (`ta`)**, draft PII-redacted summaries, identify missing information, retrieve grounded answers with citations from coordinator-approved SOP documents, pause at a **LangGraph human-in-the-loop approval checkpoint**, and monitor live station queues with 3-second polling.

> **Disclaimer & Data Policy:** This project uses synthetic data only. It does not imply departmental approval, access to live police/CCTNS systems, FIR/CSR registration, or emergency dispatch.

---

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| **User Interface** | Streamlit (`frontend/app.py`, 3-second live dashboard polling via `@st.fragment`) |
| **Application API** | Python + FastAPI (`backend/app/main.py`) |
| **Database & ORM** | PostgreSQL + SQLAlchemy 2.0 + Alembic (`database/migrations/`) |
| **LLM Runtime** | Local Ollama (`qwen2.5:3b` / `llama3.2:3b`) with JSON schema validation + automatic offline fallback |
| **Agent Orchestration** | LangGraph (`backend/app/agents/workflow.py`) with 3 allowlisted tools & human review checkpoint |
| **Knowledge Retrieval** | PostgreSQL Full-Text Search (`to_tsvector` / `to_tsquery`) + bilingual Tamil query expansion |
| **Deployment** | Docker Compose (`docker-compose.yml`) |

---

## Quick Start (Local Setup)

### 1. Configure `.env`
Copy `.env.example` to `.env` and fill in your PostgreSQL password and a random JWT secret key:
```bash
cp .env.example .env
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Database Migrations & Seed 100 Synthetic Requests + 12 Approved SOP Documents
```bash
alembic upgrade head
python scripts/seed_staff.py
```

### 4. Start the FastAPI Backend (Port 8000)
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Start the Streamlit Frontend (Port 8501)
```bash
cd frontend
streamlit run app.py --server.port 8501
```

---

## Pilot Demo Credentials

| Station | Username | Role | Password |
| :--- | :--- | :--- | :--- |
| **Station 1 (`CHN01` - Anna Nagar)** | `staff_chn1` | `station_staff` | `Police@123` |
| **Station 1 (`CHN01` - Anna Nagar)** | `coord_chn1` | `coordinator` | `Police@123` |
| **Station 2 (`MDU02` - Tallakulam)** | `staff_mdu2` | `station_staff` | `Police@123` |
| **Station 2 (`MDU02` - Tallakulam)** | `coord_mdu2` | `coordinator` | `Police@123` |

---

## Running the Acceptance Test Suite

```bash
pytest backend/tests/test_pilot_acceptance.py -v
```
