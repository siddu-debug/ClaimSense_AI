"""
ClaimSense AI Agent — LangGraph multi-agent pipeline.
Falls back to rule-based engine if no OpenAI API key is set.
"""
import os
import json
from typing import TypedDict, Literal

# Try importing LangGraph; graceful fallback if unavailable
try:
    from langgraph.graph import StateGraph, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False


# ── State schema ─────────────────────────────────────────────────────────────

class ClaimState(TypedDict):
    claim_id: str
    claim_type: str
    claim_amount: float
    incident_description: str
    fraud_score: float
    fraud_flagged: bool
    policy_number: str
    claimant_name: str
    days_since_policy: int
    num_previous_claims: int
    recommendation: str          # approve / reject / escalate
    confidence: float
    summary: str
    recommended_payout: float
    stage: str


# ── Individual agent nodes ────────────────────────────────────────────────────

def intake_agent(state: ClaimState) -> ClaimState:
    """Validates that required claim fields are present."""
    required = ["claim_amount", "incident_description", "policy_number"]
    missing = [f for f in required if not state.get(f)]
    if missing:
        state["stage"] = "intake_failed"
        state["recommendation"] = "reject"
        state["summary"] = f"Claim rejected at intake: missing fields {missing}."
        state["confidence"] = 0.95
    else:
        state["stage"] = "intake_passed"
    return state


def fraud_check_agent(state: ClaimState) -> ClaimState:
    """Routes claim based on fraud score."""
    score = state.get("fraud_score", 0.0)
    if state.get("fraud_flagged") or score > 0.75:
        state["stage"] = "fraud_detected"
    else:
        state["stage"] = "fraud_clear"
    return state


def policy_check_agent(state: ClaimState) -> ClaimState:
    """Checks if claim amount is within policy limits (rule-based demo)."""
    amount = state.get("claim_amount", 0)
    claim_type = state.get("claim_type", "motor").lower()

    limits = {"motor": 500000, "health": 1000000}
    limit = limits.get(claim_type, 500000)

    if amount > limit:
        state["stage"] = "exceeds_limit"
    elif amount <= 0:
        state["stage"] = "invalid_amount"
    else:
        state["stage"] = "policy_ok"
    return state


def assessment_agent(state: ClaimState) -> ClaimState:
    """
    Core decision engine. Uses OpenAI if API key is set,
    otherwise applies a transparent rule-based assessment.
    """
    stage = state.get("stage", "")
    amount = state.get("claim_amount", 0)
    fraud_score = state.get("fraud_score", 0)
    desc = state.get("incident_description", "")
    claim_type = state.get("claim_type", "motor")
    prev_claims = state.get("num_previous_claims", 0)

    # ── AI-powered assessment (if OpenAI key available) ──────────────────────
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key and api_key.startswith("sk-"):
        try:
            from langchain_openai import ChatOpenAI
            from langchain.prompts import ChatPromptTemplate

            llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0, api_key=api_key)
            prompt = ChatPromptTemplate.from_messages([
                ("system", (
                    "You are an expert insurance claims assessor. "
                    "Evaluate the claim and respond ONLY with valid JSON: "
                    '{"recommendation":"approve|reject|escalate","confidence":0.0-1.0,'
                    '"summary":"<50-word explanation>","recommended_payout":<number>}'
                )),
                ("human", (
                    f"Claim Type: {claim_type}\n"
                    f"Amount: ₹{amount:,.0f}\n"
                    f"Description: {desc}\n"
                    f"Fraud Score: {fraud_score:.2f}\n"
                    f"Previous Claims: {prev_claims}\n"
                    f"Stage: {stage}"
                ))
            ])
            response = llm.invoke(prompt.format_messages())
            result = json.loads(response.content)
            state["recommendation"] = result.get("recommendation", "escalate")
            state["confidence"] = float(result.get("confidence", 0.7))
            state["summary"] = result.get("summary", "AI assessment complete.")
            state["recommended_payout"] = float(result.get("recommended_payout", amount * 0.8))
            state["stage"] = "assessed_by_ai"
            return state
        except Exception:
            pass  # Fall through to rule-based

    # ── Rule-based assessment fallback ────────────────────────────────────────
    if stage in ("fraud_detected",):
        state["recommendation"] = "reject"
        state["confidence"] = 0.88
        state["summary"] = (
            f"Claim flagged for potential fraud (score: {fraud_score:.0%}). "
            "Multiple risk indicators detected. Recommended for investigation."
        )
        state["recommended_payout"] = 0.0

    elif stage in ("exceeds_limit",):
        state["recommendation"] = "escalate"
        state["confidence"] = 0.80
        state["summary"] = (
            f"Claim amount ₹{amount:,.0f} exceeds policy limit. "
            "Escalated for senior adjuster review."
        )
        state["recommended_payout"] = amount * 0.6

    elif stage in ("invalid_amount", "intake_failed"):
        state["recommendation"] = "reject"
        state["confidence"] = 0.95
        state["summary"] = "Claim rejected due to invalid or missing information."
        state["recommended_payout"] = 0.0

    else:
        # Clean claim — approve with scaled payout
        payout_ratio = 0.9 if fraud_score < 0.2 else 0.75
        if prev_claims > 2:
            payout_ratio -= 0.05
        state["recommendation"] = "approve"
        state["confidence"] = round(0.95 - fraud_score * 0.3, 2)
        state["recommended_payout"] = round(amount * payout_ratio, 2)
        state["summary"] = (
            f"Claim verified successfully. Low fraud risk ({fraud_score:.0%}). "
            f"Recommended payout: ₹{state['recommended_payout']:,.0f} "
            f"({int(payout_ratio*100)}% of claimed amount)."
        )

    state["stage"] = "assessment_complete"
    return state


# ── Router functions ──────────────────────────────────────────────────────────

def route_after_intake(state: ClaimState) -> Literal["fraud_check", "assessment"]:
    return "assessment" if state["stage"] == "intake_failed" else "fraud_check"

def route_after_fraud(state: ClaimState) -> Literal["policy_check", "assessment"]:
    return "assessment" if state["stage"] == "fraud_detected" else "policy_check"

def route_after_policy(state: ClaimState) -> Literal["assessment"]:
    return "assessment"


# ── Build graph ───────────────────────────────────────────────────────────────

def build_graph():
    if not LANGGRAPH_AVAILABLE:
        return None

    graph = StateGraph(ClaimState)
    graph.add_node("intake", intake_agent)
    graph.add_node("fraud_check", fraud_check_agent)
    graph.add_node("policy_check", policy_check_agent)
    graph.add_node("assessment", assessment_agent)

    graph.set_entry_point("intake")
    graph.add_conditional_edges("intake", route_after_intake, {
        "fraud_check": "fraud_check",
        "assessment": "assessment"
    })
    graph.add_conditional_edges("fraud_check", route_after_fraud, {
        "policy_check": "policy_check",
        "assessment": "assessment"
    })
    graph.add_conditional_edges("policy_check", route_after_policy, {
        "assessment": "assessment"
    })
    graph.add_edge("assessment", END)
    return graph.compile()


_graph = None

def analyze_claim(claim_data: dict) -> dict:
    """Main entry point — runs the full agent pipeline."""
    global _graph
    if _graph is None and LANGGRAPH_AVAILABLE:
        _graph = build_graph()

    initial_state: ClaimState = {
        "claim_id": claim_data.get("claim_number", ""),
        "claim_type": claim_data.get("claim_type", "motor"),
        "claim_amount": float(claim_data.get("claim_amount", 0)),
        "incident_description": claim_data.get("incident_description", ""),
        "fraud_score": float(claim_data.get("fraud_score", 0)),
        "fraud_flagged": bool(claim_data.get("fraud_flagged", False)),
        "policy_number": claim_data.get("policy_number", ""),
        "claimant_name": claim_data.get("claimant_name", ""),
        "days_since_policy": int(claim_data.get("days_since_policy", 365)),
        "num_previous_claims": int(claim_data.get("num_previous_claims", 0)),
        "recommendation": "pending",
        "confidence": 0.0,
        "summary": "",
        "recommended_payout": 0.0,
        "stage": "init",
    }

    if _graph:
        final_state = _graph.invoke(initial_state)
    else:
        # Sequential fallback if LangGraph not installed
        state = intake_agent(initial_state)
        if state["stage"] != "intake_failed":
            state = fraud_check_agent(state)
            if state["stage"] != "fraud_detected":
                state = policy_check_agent(state)
        state = assessment_agent(state)
        final_state = state

    return {
        "recommendation": final_state["recommendation"],
        "confidence": final_state["confidence"],
        "summary": final_state["summary"],
        "recommended_payout": final_state["recommended_payout"],
        "stage": final_state["stage"],
    }
