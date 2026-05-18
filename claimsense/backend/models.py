from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, Enum
from sqlalchemy.sql import func
from database import Base
import enum

class ClaimStatus(str, enum.Enum):
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    FRAUD_FLAGGED = "fraud_flagged"
    AI_APPROVED = "ai_approved"
    AI_REJECTED = "ai_rejected"
    ESCALATED = "escalated"
    SETTLED = "settled"

class ClaimType(str, enum.Enum):
    MOTOR = "motor"
    HEALTH = "health"

class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    claim_number = Column(String, unique=True, index=True)
    claimant_name = Column(String, nullable=False)
    claimant_email = Column(String, nullable=False)
    claimant_phone = Column(String)
    claim_type = Column(String, nullable=False)
    policy_number = Column(String, nullable=False)
    incident_date = Column(String, nullable=False)
    incident_description = Column(Text, nullable=False)
    claim_amount = Column(Float, nullable=False)
    status = Column(String, default=ClaimStatus.SUBMITTED)

    # AI Analysis results
    fraud_score = Column(Float, default=0.0)
    fraud_flagged = Column(Boolean, default=False)
    ai_recommendation = Column(String, default="pending")  # approve/reject/escalate
    ai_confidence = Column(Float, default=0.0)
    ai_summary = Column(Text, default="")
    recommended_payout = Column(Float, default=0.0)

    # Document paths
    document_paths = Column(Text, default="")  # comma-separated

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(String, default="adjuster")  # adjuster / admin
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
