from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from database import engine, Base
from routers.claims import router as claims_router
from models import Claim, User  # ensure models are registered

# Seed demo data on startup
def seed_demo_data():
    from database import SessionLocal
    from models import ClaimStatus
    from routers.claims import generate_claim_number, run_ai_pipeline
    db = SessionLocal()
    try:
        if db.query(Claim).count() > 0:
            return
        demo_claims = [
            {"claimant_name": "Priya Sharma", "claimant_email": "priya@example.com",
             "claim_type": "motor", "policy_number": "POL-2023-001",
             "incident_date": "2024-03-10", "incident_description":
             "Rear-end collision on NH48. Vehicle rear bumper and boot lid damaged. Other driver at fault.",
             "claim_amount": 85000, "days_since_policy": 400, "num_previous_claims": 0, "amount_to_premium_ratio": 1.2},
            {"claimant_name": "Rahul Verma", "claimant_email": "rahul@example.com",
             "claim_type": "health", "policy_number": "POL-2023-042",
             "incident_date": "2024-03-12", "incident_description":
             "Emergency appendectomy surgery at Apollo Hospital. Total hospitalization 3 days.",
             "claim_amount": 145000, "days_since_policy": 730, "num_previous_claims": 1, "amount_to_premium_ratio": 2.1},
            {"claimant_name": "Anil Kumar", "claimant_email": "anil@example.com",
             "claim_type": "motor", "policy_number": "POL-2022-088",
             "incident_date": "2024-03-15", "incident_description":
             "Total loss claim. Vehicle submerged during flash flood. Third claim this year.",
             "claim_amount": 620000, "days_since_policy": 45, "num_previous_claims": 4, "amount_to_premium_ratio": 8.5},
            {"claimant_name": "Meena Patel", "claimant_email": "meena@example.com",
             "claim_type": "health", "policy_number": "POL-2023-115",
             "incident_date": "2024-03-18", "incident_description":
             "Knee replacement surgery (bilateral). Planned procedure at Fortis Hospital.",
             "claim_amount": 320000, "days_since_policy": 180, "num_previous_claims": 0, "amount_to_premium_ratio": 3.8},
            {"claimant_name": "Suresh Reddy", "claimant_email": "suresh@example.com",
             "claim_type": "motor", "policy_number": "POL-2024-007",
             "incident_date": "2024-03-20", "incident_description":
             "Minor scratch on left door panel in parking lot. Repair estimate attached.",
             "claim_amount": 12000, "days_since_policy": 60, "num_previous_claims": 0, "amount_to_premium_ratio": 0.5},
        ]
        for d in demo_claims:
            claim = Claim(
                claim_number=generate_claim_number(),
                claimant_name=d["claimant_name"],
                claimant_email=d["claimant_email"],
                claimant_phone="9876543210",
                claim_type=d["claim_type"],
                policy_number=d["policy_number"],
                incident_date=d["incident_date"],
                incident_description=d["incident_description"],
                claim_amount=d["claim_amount"],
                status=ClaimStatus.SUBMITTED,
            )
            db.add(claim)
            db.commit()
            db.refresh(claim)
            run_ai_pipeline(claim, d["days_since_policy"], d["num_previous_claims"], d["amount_to_premium_ratio"], db)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_demo_data()
    yield

app = FastAPI(
    title="ClaimSense AI",
    description="AI-Powered End-to-End Insurance Claims Automation",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(claims_router)

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
def root():
    return {"message": "ClaimSense AI API", "docs": "/docs", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}
