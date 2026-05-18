# ClaimSense AI — End-to-End Insurance Claims Automation

## Tech Stack
- **Frontend**: React + Tailwind CSS
- **Backend**: FastAPI (Python)
- **AI Agent**: LangChain + LangGraph
- **ML**: XGBoost (Fraud Detection)
- **Database**: SQLite (local dev) → PostgreSQL (production)

## Quick Start

### 1. Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 2. Frontend
```bash
cd frontend
npm install
npm start
```

### 3. Open App
- Claimant Portal: http://localhost:3000
- Adjuster Dashboard: http://localhost:3000/dashboard
- API Docs: http://localhost:8000/docs

## Project Structure
```
claimsense/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── routers/
│   │   ├── claims.py        # Claims CRUD endpoints
│   │   └── auth.py          # Auth endpoints
│   ├── agents/
│   │   └── claims_agent.py  # LangGraph AI agent
│   ├── ml/
│   │   └── fraud_detector.py # XGBoost fraud model
│   ├── models.py            # DB models
│   ├── database.py          # DB connection
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── pages/
    │   │   ├── ClaimPortal.jsx      # Customer claim submission
    │   │   └── Dashboard.jsx        # Adjuster dashboard
    │   ├── components/
    │   │   ├── ClaimCard.jsx
    │   │   ├── StatusBadge.jsx
    │   │   └── Navbar.jsx
    │   └── App.jsx
    └── package.json
```
