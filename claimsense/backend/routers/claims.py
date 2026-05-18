from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import uuid, os, aiofiles

from database import get_db
from models import Claim, ClaimStatus
from ml.fraud_detector import get_fraud_score
from agents.claims_agent import analyze_claim
from pydantic import BaseModel

router = APIRouter(prefix="/claims", tags=["claims"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ── Pydantic schemas ──────────────────────────────────────────────────────────

class ClaimCreate(BaseModel):
    claimant_name: str
    claimant_email: str
    claimant_phone: Optional[str] = ""
    claim_type: str          # motor | health
    policy_number: str
    incident_date: str
    incident_description: str
    claim_amount: float
    days_since_policy: Optional[int] = 365
    num_previous_claims: Optional[int] = 0
    amount_to_premium_ratio: Optional[float] = 1.0

class ClaimOut(BaseModel):
    id: int
    claim_number: str
    claimant_name: str
    claimant_email: str
    claim_type: str
    policy_number: str
    incident_date: str
    incident_description: str
    claim_amount: float
    status: str
    fraud_score: float
    fraud_flagged: bool
    ai_recommendation: str
    ai_confidence: float
    ai_summary: str
    recommended_payout: float
    created_at: datetime

    class Config:
        from_attributes = True

class StatusUpdate(BaseModel):
    status: str
    adjuster_note: Optional[str] = ""


# ── Helpers ───────────────────────────────────────────────────────────────────

def generate_claim_number() -> str:
    return f"CLM-{datetime.now().strftime('%Y%m')}-{str(uuid.uuid4())[:6].upper()}"


def run_ai_pipeline(claim: Claim, days_since_policy: int, num_previous_claims: int,
                    amount_to_premium_ratio: float, db: Session):
    """Run fraud detection + AI agent and save results."""
    incident_hour = 12
    try:
        incident_hour = int(claim.incident_date.split("T")[1][:2]) if "T" in claim.incident_date else 12
    except Exception:
        pass

    fraud_result = get_fraud_score(
        claim_amount=claim.claim_amount,
        days_since_policy=days_since_policy,
        num_previous_claims=num_previous_claims,
        claim_type=claim.claim_type,
        incident_hour=incident_hour,
        amount_to_premium_ratio=amount_to_premium_ratio,
    )

    claim.fraud_score = fraud_result["fraud_score"]
    claim.fraud_flagged = fraud_result["fraud_flagged"]

    ai_input = {
        "claim_number": claim.claim_number,
        "claim_type": claim.claim_type,
        "claim_amount": claim.claim_amount,
        "incident_description": claim.incident_description,
        "policy_number": claim.policy_number,
        "claimant_name": claim.claimant_name,
        "fraud_score": claim.fraud_score,
        "fraud_flagged": claim.fraud_flagged,
        "days_since_policy": days_since_policy,
        "num_previous_claims": num_previous_claims,
    }
    ai_result = analyze_claim(ai_input)

    claim.ai_recommendation = ai_result["recommendation"]
    claim.ai_confidence = ai_result["confidence"]
    claim.ai_summary = ai_result["summary"]
    claim.recommended_payout = ai_result["recommended_payout"]

    # Auto-set status
    if fraud_result["fraud_flagged"]:
        claim.status = ClaimStatus.FRAUD_FLAGGED
    elif ai_result["recommendation"] == "approve":
        claim.status = ClaimStatus.AI_APPROVED
    elif ai_result["recommendation"] == "reject":
        claim.status = ClaimStatus.AI_REJECTED
    else:
        claim.status = ClaimStatus.ESCALATED

    db.commit()
    db.refresh(claim)
    return claim


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/", response_model=ClaimOut, status_code=201)
def submit_claim(claim_in: ClaimCreate, db: Session = Depends(get_db)):
    """Submit a new insurance claim."""
    claim = Claim(
        claim_number=generate_claim_number(),
        claimant_name=claim_in.claimant_name,
        claimant_email=claim_in.claimant_email,
        claimant_phone=claim_in.claimant_phone,
        claim_type=claim_in.claim_type,
        policy_number=claim_in.policy_number,
        incident_date=claim_in.incident_date,
        incident_description=claim_in.incident_description,
        claim_amount=claim_in.claim_amount,
        status=ClaimStatus.SUBMITTED,
    )
    db.add(claim)
    db.commit()
    db.refresh(claim)

    claim = run_ai_pipeline(
        claim,
        days_since_policy=claim_in.days_since_policy,
        num_previous_claims=claim_in.num_previous_claims,
        amount_to_premium_ratio=claim_in.amount_to_premium_ratio,
        db=db
    )
    return claim


@router.get("/", response_model=List[ClaimOut])
def list_claims(skip: int = 0, limit: int = 50,
                status: Optional[str] = None,
                claim_type: Optional[str] = None,
                db: Session = Depends(get_db)):
    """List all claims with optional filters."""
    q = db.query(Claim)
    if status:
        q = q.filter(Claim.status == status)
    if claim_type:
        q = q.filter(Claim.claim_type == claim_type)
    return q.order_by(Claim.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """Dashboard statistics."""
    all_claims = db.query(Claim).all()
    total = len(all_claims)
    if total == 0:
        return {"total": 0, "approved": 0, "rejected": 0, "fraud_flagged": 0,
                "escalated": 0, "pending": 0, "total_amount": 0,
                "approved_amount": 0, "avg_fraud_score": 0}

    approved = sum(1 for c in all_claims if c.status == ClaimStatus.AI_APPROVED)
    rejected = sum(1 for c in all_claims if c.status == ClaimStatus.AI_REJECTED)
    fraud = sum(1 for c in all_claims if c.fraud_flagged)
    escalated = sum(1 for c in all_claims if c.status == ClaimStatus.ESCALATED)
    pending = sum(1 for c in all_claims if c.status in (ClaimStatus.SUBMITTED, ClaimStatus.UNDER_REVIEW))

    return {
        "total": total,
        "approved": approved,
        "rejected": rejected,
        "fraud_flagged": fraud,
        "escalated": escalated,
        "pending": pending,
        "total_amount": round(sum(c.claim_amount for c in all_claims), 2),
        "approved_amount": round(sum(c.recommended_payout for c in all_claims if c.status == ClaimStatus.AI_APPROVED), 2),
        "avg_fraud_score": round(sum(c.fraud_score for c in all_claims) / total, 3),
    }


@router.get("/{claim_id}", response_model=ClaimOut)
def get_claim(claim_id: int, db: Session = Depends(get_db)):
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim


@router.get("/number/{claim_number}", response_model=ClaimOut)
def get_claim_by_number(claim_number: str, db: Session = Depends(get_db)):
    claim = db.query(Claim).filter(Claim.claim_number == claim_number).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim


@router.patch("/{claim_id}/status", response_model=ClaimOut)
def update_status(claim_id: int, update: StatusUpdate, db: Session = Depends(get_db)):
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    claim.status = update.status
    db.commit()
    db.refresh(claim)
    return claim


@router.post("/{claim_id}/reanalyze", response_model=ClaimOut)
def reanalyze_claim(claim_id: int, db: Session = Depends(get_db)):
    """Re-run AI pipeline on an existing claim."""
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    claim = run_ai_pipeline(claim, 365, 0, 1.0, db)
    return claim
