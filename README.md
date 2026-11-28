# Tamil Nadu Police Service Request & Knowledge Assistant

## Project Overview

An internal web application pilot for Tamil Nadu Police station staff and coordinators to record non-emergency administrative public service requests (`document_request`, `permission_request`, `general_enquiry`) in **English (`en`)** and **Tamil (`ta`)**.

The application helps staff draft PII-redacted summaries, identify missing information, retrieve grounded answers with citations from coordinator-approved SOP documents, pause at a **LangGraph human-in-the-loop approval checkpoint**, and monitor live station queues with 3-second polling.

> **Disclaimer & Data Policy:** This project uses synthetic data only. It does not imply departmental approval, access to live police/CCTNS systems, FIR/CSR registration, or emergency dispatch.

---

## Technology Stack

| Layer | Technology |
|---|---|
| **User Interface** | Streamlit (`frontend/app.py`) with 3-second live dashboard polling using `@st.fragment` |
| **Application API** | Python + FastAPI (`backend/app/main.py`) |
| **Database & ORM** | PostgreSQL + SQLAlchemy 2.0 + Alembic (`database/migrations/`) |
| **LLM Runtime** | Local Ollama (`qwen2.5:3b` / `llama3.2:3b`) with JSON schema validation and automatic offline fallback |
| **Agent Orchestration** | LangGraph (`backend/app/agents/workflow.py`) with 3 allowlisted tools and a human review checkpoint |
| **Knowledge Retrieval** | PostgreSQL Full-Text Search (`to_tsvector` / `to_tsquery`) with bilingual Tamil query expansion |
| **Deployment** | Docker Compose (`docker-compose.yml`) |

---

## Quick Start (Local Setup)

### Prerequisites

- Python 3.11 or later
- PostgreSQL
- Ollama (optional; the application supports an offline fallback)
- Git (optional, for cloning the repository)

### 1. Clone the Repository

```bash
git clone https://github.com/sandhiyalakshmi130-dot/TamilNadu-Police-Service-Request-Assistant.git
cd TamilNadu-Police-Service-Request-Assistant
```

### 2. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Open `.env` and configure your PostgreSQL password and a strong JWT secret key.

**Important:** Never upload your actual `.env` file or real credentials to GitHub.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Database Migrations and Seed Data

Run the database migration:

```bash
alembic upgrade head
```

Seed the demo staff and synthetic project data:

```bash
python scripts/seed_staff.py
```

### 5. Start the FastAPI Backend

Open a terminal and run:

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at:

`http://localhost:8000`

FastAPI documentation:

`http://localhost:8000/docs`

### 6. Start the Streamlit Frontend

Open a **second terminal** from the project root and run:

```bash
cd frontend
streamlit run app.py --server.port 8501
```

The application will be available at:

`http://localhost:8501`

---

## Pilot Demo Credentials

| Station | Username | Role | Password |
|---|---|---|---|
| Station 1 (`CHN01` - Anna Nagar) | `staff_chn1` | `station_staff` | `configured locally` |
| Station 1 (`CHN01` - Anna Nagar) | `coord_chn1` | `coordinator` | `configured locally` |
| Station 2 (`MDU02` - Tallakulam) | `staff_mdu2` | `station_staff` | `configured locally` |
| Station 2 (`MDU02` - Tallakulam) | `coord_mdu2` | `coordinator` | `configured locally` |

> **Note:** These are demo credentials for the synthetic pilot environment only. Change them before any deployment beyond local demonstration.

---

## Running the Acceptance Test Suite

From the project root, run:

```bash
pytest backend/tests/test_pilot_acceptance.py -v
```

This test suite checks the pilot's main acceptance requirements, including database integrity, station-level access isolation, approval checkpoint behavior, grounded knowledge retrieval, Tamil support, prompt-injection resistance, and dashboard performance.

---

## Key Features

- Bilingual request handling in English and Tamil.
- Non-emergency administrative request management.
- PII redaction before sending relevant context to the language model.
- Identification of missing request information.
- SOP-based knowledge retrieval with citations.
- LangGraph workflow orchestration.
- Human review and approval before request execution.
- Station-scoped access control.
- Live dashboard updates with 3-second polling.
- Synthetic demo data for pilot testing.

---

## Project Scope

This application is designed as a pilot assistant for administrative public service requests. It is not a replacement for official police systems or procedures and does not handle emergency dispatch, FIR/CSR registration, or live CCTNS operations.
