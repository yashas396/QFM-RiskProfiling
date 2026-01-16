"""
PM-JAY Risk Profiling Engine - Data Schemas

Pydantic models for data validation and API contracts.
Reference: PRD Section 05 - Data Model
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Dict, List, Optional, Any
from enum import Enum

from pydantic import BaseModel, Field, field_validator


# ============================================
# Enums
# ============================================
class ClaimStatus(str, Enum):
    """Claim processing status."""
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    UNDER_REVIEW = "UNDER_REVIEW"


class RiskTier(str, Enum):
    """Risk classification tier."""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class RoutingDecision(str, Enum):
    """Claim routing decision."""
    AUTO_APPROVE = "AUTO_APPROVE"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    DENY = "DENY"


class AuditOutcomeType(str, Enum):
    """Audit outcome classification."""
    FRAUD_CONFIRMED = "FRAUD_CONFIRMED"
    PARTIAL_FRAUD = "PARTIAL_FRAUD"
    CLEARED = "CLEARED"
    INCONCLUSIVE = "INCONCLUSIVE"


class AuditType(str, Enum):
    """Type of audit."""
    ROUTINE = "ROUTINE"
    TRIGGERED = "TRIGGERED"
    RANDOM = "RANDOM"


class FraudType(str, Enum):
    """Types of fraud detected."""
    PHANTOM = "PHANTOM"
    UPCODING = "UPCODING"
    UNBUNDLING = "UNBUNDLING"
    UNNECESSARY_SERVICES = "UNNECESSARY_SERVICES"
    DUPLICATE_BILLING = "DUPLICATE_BILLING"


class ProviderType(str, Enum):
    """Hospital/Provider classification."""
    PUBLIC = "PUBLIC"
    PRIVATE = "PRIVATE"
    TRUST = "TRUST"


class CityTier(str, Enum):
    """City tier classification."""
    TIER1 = "TIER1"
    TIER2 = "TIER2"
    TIER3 = "TIER3"
    TIER4 = "TIER4"


# ============================================
# Core Data Models
# ============================================
class Claim(BaseModel):
    """
    Claims data model.

    Reference: PRD Section 05.2.1 - Claims Table
    """
    claim_id: str = Field(..., description="Unique claim identifier")
    preauth_id: Optional[str] = Field(None, description="Pre-authorization ID")
    provider_id: str = Field(..., description="Hospital/provider identifier")
    beneficiary_id: str = Field(..., description="De-identified beneficiary ID")

    # Clinical Details
    icd_primary: Optional[str] = Field(None, description="Primary ICD code")
    icd_secondary: Optional[List[str]] = Field(default_factory=list, description="Secondary ICD codes")
    procedure_code: str = Field(..., description="Procedure code")
    package_code: Optional[str] = Field(None, description="Package code")
    package_name: Optional[str] = Field(None, description="Package name")

    # Financial
    claim_amount: float = Field(..., ge=0, description="Claimed amount in INR")
    approved_amount: Optional[float] = Field(None, ge=0, description="Approved amount")
    deduction_amount: Optional[float] = Field(None, ge=0, description="Deduction amount")

    # Timestamps
    admission_date: Optional[date] = Field(None, description="Admission date")
    discharge_date: Optional[date] = Field(None, description="Discharge date")
    claim_submission_ts: datetime = Field(..., description="Claim submission timestamp")
    preauth_approval_ts: Optional[datetime] = Field(None, description="Pre-auth approval timestamp")

    # Status
    claim_status: ClaimStatus = Field(ClaimStatus.PENDING, description="Current claim status")

    # Provider Details
    attending_physician: Optional[str] = Field(None, description="Attending physician ID")
    operating_physician: Optional[str] = Field(None, description="Operating physician ID")

    @field_validator('discharge_date')
    @classmethod
    def discharge_after_admission(cls, v, info):
        """Validate discharge date is after admission date."""
        if v and info.data.get('admission_date') and v < info.data['admission_date']:
            raise ValueError('Discharge date must be after admission date')
        return v


class Provider(BaseModel):
    """
    Provider/Hospital data model.

    Reference: PRD Section 05.2.2 - Provider Table
    """
    provider_id: str = Field(..., description="Unique provider identifier")
    provider_name: str = Field(..., description="Provider name")

    # Classification
    provider_type: Optional[ProviderType] = Field(None, description="Provider type")
    ownership_type: Optional[str] = Field(None, description="Ownership type")
    specialty_primary: Optional[str] = Field(None, description="Primary specialty")
    specialties: Optional[List[str]] = Field(default_factory=list, description="All specialties")

    # Location
    state_code: str = Field(..., description="State code")
    district_code: Optional[str] = Field(None, description="District code")
    city_tier: Optional[CityTier] = Field(None, description="City tier")
    region_id: Optional[str] = Field(None, description="Region identifier")

    # Capacity
    bed_count: Optional[int] = Field(None, ge=1, description="Number of beds")
    empanelment_date: Optional[date] = Field(None, description="Empanelment date")
    accreditation_status: Optional[str] = Field(None, description="Accreditation status")

    # Risk Tracking (computed)
    current_risk_score: Optional[float] = Field(None, ge=0, le=1, description="Current risk score")
    risk_score_30d: Optional[float] = Field(None, ge=0, le=1, description="30-day risk score")
    risk_score_90d: Optional[float] = Field(None, ge=0, le=1, description="90-day risk score")
    last_audit_date: Optional[date] = Field(None, description="Last audit date")
    audit_outcome: Optional[AuditOutcomeType] = Field(None, description="Last audit outcome")


class BeneficiaryFeatures(BaseModel):
    """
    Beneficiary features data model (de-identified).

    Reference: PRD Section 05.2.3 - Beneficiary Features Table
    """
    beneficiary_id: str = Field(..., description="De-identified beneficiary ID")

    # Demographics (aggregated, not PII)
    age_bucket: Optional[str] = Field(None, description="Age bucket")
    gender: Optional[str] = Field(None, max_length=1, description="Gender")
    state_code: Optional[str] = Field(None, description="State code")

    # Utilization Patterns
    total_claims_12m: int = Field(0, ge=0, description="Total claims in 12 months")
    total_amount_12m: float = Field(0, ge=0, description="Total amount in 12 months")
    unique_providers_12m: int = Field(0, ge=0, description="Unique providers in 12 months")
    unique_procedures_12m: int = Field(0, ge=0, description="Unique procedures in 12 months")

    # Anomaly Indicators
    anomaly_score: Optional[float] = Field(None, ge=0, le=1, description="Anomaly score")
    repeat_admission_flag: bool = Field(False, description="Repeat admission flag")
    multi_provider_flag: bool = Field(False, description="Multiple provider flag")


class AuditOutcome(BaseModel):
    """
    Audit outcome data model.

    Reference: PRD Section 05.2.4 - Audit Outcomes Table
    """
    audit_id: str = Field(..., description="Unique audit identifier")
    provider_id: str = Field(..., description="Provider identifier")

    # Audit Details
    audit_type: AuditType = Field(..., description="Type of audit")
    audit_start_date: date = Field(..., description="Audit start date")
    audit_end_date: Optional[date] = Field(None, description="Audit end date")

    # Findings
    outcome: AuditOutcomeType = Field(..., description="Audit outcome")
    fraud_amount: Optional[float] = Field(None, ge=0, description="Total fraud amount found")
    recovery_amount: Optional[float] = Field(None, ge=0, description="Amount recovered")

    # Claims Reviewed
    claims_reviewed: int = Field(0, ge=0, description="Number of claims reviewed")
    claims_fraudulent: int = Field(0, ge=0, description="Number of fraudulent claims")
    fraud_types: Optional[List[FraudType]] = Field(default_factory=list, description="Types of fraud found")

    # Evidence
    evidence_summary: Optional[str] = Field(None, description="Evidence summary")


# ============================================
# Risk Score Models
# ============================================
class ClaimRiskScore(BaseModel):
    """
    Claim risk score output.

    Reference: PRD Section 05.4.1 - Claim Risk Scores
    """
    claim_id: str = Field(..., description="Claim identifier")
    fraud_probability: float = Field(..., ge=0, le=1, description="Fraud probability")
    model_version: str = Field(..., description="Model version used")

    # Routing Decision
    routing_decision: RoutingDecision = Field(..., description="Routing decision")
    confidence_level: str = Field(..., description="Confidence level (HIGH/MEDIUM/LOW)")

    # Explainability
    top_features: Optional[List[Dict[str, Any]]] = Field(
        default_factory=list,
        description="Top contributing features"
    )
    reason_codes: Optional[List[str]] = Field(
        default_factory=list,
        description="Reason codes"
    )

    scored_at: datetime = Field(default_factory=datetime.utcnow, description="Scoring timestamp")


class ProviderRiskScore(BaseModel):
    """
    Provider risk score output.

    Reference: PRD Section 05.4.2 - Provider Risk Scores
    """
    provider_id: str = Field(..., description="Provider identifier")
    score_date: date = Field(..., description="Score date")

    # Risk Scores
    risk_score_composite: float = Field(..., ge=0, le=1, description="Composite risk score")
    risk_score_volume: Optional[float] = Field(None, ge=0, le=1, description="Volume-based risk")
    risk_score_amount: Optional[float] = Field(None, ge=0, le=1, description="Amount-based risk")
    risk_score_pattern: Optional[float] = Field(None, ge=0, le=1, description="Pattern-based risk")
    risk_score_network: Optional[float] = Field(None, ge=0, le=1, description="Network-based risk")

    # Classification
    risk_tier: RiskTier = Field(..., description="Risk tier classification")

    # Audit Recommendation
    audit_priority: Optional[int] = Field(None, ge=1, description="Audit priority rank")
    expected_recovery: Optional[float] = Field(None, ge=0, description="Expected fraud recovery")
    audit_cost_estimate: Optional[float] = Field(None, ge=0, description="Estimated audit cost")


# ============================================
# Optimization Result Models
# ============================================
class AuditSelectionResult(BaseModel):
    """
    QUBO Audit Selection result.

    Reference: PRD Section 05.5.1 - Audit Selection Results
    """
    selection_id: str = Field(..., description="Selection identifier")
    selection_date: date = Field(..., description="Selection date")

    # Problem Parameters
    total_budget: float = Field(..., ge=0, description="Total budget")
    total_capacity: int = Field(..., ge=1, description="Investigator capacity")
    num_candidates: int = Field(..., ge=1, description="Number of candidate providers")

    # Solution
    selected_providers: List[str] = Field(..., description="Selected provider IDs")
    num_selected: int = Field(..., ge=0, description="Number selected")
    total_expected_recovery: float = Field(..., ge=0, description="Total expected recovery")
    total_audit_cost: float = Field(..., ge=0, description="Total audit cost")

    # Solver Info
    solver_used: str = Field(..., description="Solver used")
    solve_time_seconds: float = Field(..., ge=0, description="Solve time in seconds")
    objective_value: float = Field(..., description="Objective value")
    is_feasible: bool = Field(..., description="Solution feasibility")

    # Constraints
    budget_utilization: float = Field(..., ge=0, le=1, description="Budget utilization")
    coverage_by_region: Dict[str, int] = Field(..., description="Coverage by region")


class RingDiscoveryResult(BaseModel):
    """
    QUBO Ring Discovery result.

    Reference: PRD Section 05.5.2 - Ring Discovery Results
    """
    discovery_id: str = Field(..., description="Discovery identifier")
    trigger_provider_id: str = Field(..., description="Trigger provider ID")
    discovery_date: datetime = Field(default_factory=datetime.utcnow, description="Discovery timestamp")

    # Graph Info
    graph_nodes: int = Field(..., ge=1, description="Total graph nodes")
    graph_edges: int = Field(..., ge=0, description="Total graph edges")

    # Solution
    num_communities: int = Field(..., ge=1, description="Number of communities found")
    ring_nodes: List[str] = Field(..., description="Nodes in detected ring")
    ring_score: float = Field(..., description="Ring score")
    modularity_score: float = Field(..., description="Modularity score")

    # Solver Info
    solver_used: str = Field(..., description="Solver used")
    solve_time_seconds: float = Field(..., ge=0, description="Solve time in seconds")

    # Evidence
    evidence_summary: str = Field(..., description="Evidence summary")
    entity_types: Optional[Dict[str, List[str]]] = Field(
        default_factory=dict,
        description="Entity types breakdown"
    )


# ============================================
# API Request/Response Models
# ============================================
class ClaimScoreRequest(BaseModel):
    """Request model for claim scoring API."""
    claim_id: str
    provider_id: str
    beneficiary_id: str
    procedure_code: str
    icd_primary: Optional[str] = None
    claim_amount: float
    admission_date: Optional[date] = None
    discharge_date: Optional[date] = None
    attending_physician: Optional[str] = None


class AuditSelectionRequest(BaseModel):
    """Request model for audit selection API."""
    budget: float = Field(..., gt=0, description="Total budget")
    capacity: int = Field(..., gt=0, description="Investigator capacity")
    regions: Optional[Dict[str, Dict[str, int]]] = Field(
        None,
        description="Region constraints {region_id: {min: X, max: Y}}"
    )
    solver: str = Field("AUTO", description="Solver preference")
    time_limit_seconds: int = Field(60, ge=1, le=300, description="Time limit")
    include_benchmark: bool = Field(False, description="Include classical benchmark")


class RingDiscoveryRequest(BaseModel):
    """Request model for ring discovery API."""
    trigger_provider_id: str = Field(..., description="Trigger provider ID")
    graph_depth: int = Field(2, ge=1, le=4, description="Graph expansion depth")
    num_communities: int = Field(4, ge=2, le=10, description="Number of communities")
    solver: str = Field("AUTO", description="Solver preference")
    time_limit_seconds: int = Field(60, ge=1, le=300, description="Time limit")


class EvidenceCard(BaseModel):
    """Evidence card for investigators."""
    evidence_id: str
    generated_at: datetime
    claim_summary: Dict[str, Any]
    risk_factors: List[Dict[str, Any]]
    provider_context: Dict[str, Any]
    recommended_actions: List[str]
    supporting_claims: List[Dict[str, Any]]
