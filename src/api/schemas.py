"""
PM-JAY Risk Profiling Engine - API Schemas

Pydantic models for REST API request/response validation.
Reference: PRD Section 05 - API Specifications
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, date
from pydantic import BaseModel, Field, validator
from enum import Enum


# =============================================================================
# ENUMS
# =============================================================================

class RiskTierEnum(str, Enum):
    """Risk tier classification."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RoutingDecisionEnum(str, Enum):
    """Claim routing decision."""
    AUTO_APPROVE = "auto_approve"
    STANDARD_REVIEW = "standard_review"
    ENHANCED_REVIEW = "enhanced_review"
    SPECIAL_INVESTIGATION = "special_investigation"


class SolverTypeEnum(str, Enum):
    """Optimization solver type."""
    AUTO = "auto"
    DWAVE_CQM = "dwave_cqm"
    DWAVE_BQM = "dwave_bqm"
    ORTOOLS = "ortools"
    LOUVAIN = "louvain"
    SIMULATED_ANNEALING = "simulated_annealing"


# =============================================================================
# HEALTH & STATUS
# =============================================================================

class ServiceStatus(BaseModel):
    """Individual service status."""
    name: str
    status: str = Field(..., description="healthy, degraded, or unhealthy")
    latency_ms: Optional[float] = None
    details: Optional[Dict[str, Any]] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Overall system status")
    version: str = Field(..., description="API version")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    services: List[ServiceStatus] = Field(default_factory=list)
    quantum_available: bool = Field(False, description="D-Wave connectivity status")


# =============================================================================
# CLAIM SCORING
# =============================================================================

class ClaimInput(BaseModel):
    """Single claim input for scoring."""
    claim_id: str = Field(..., description="Unique claim identifier")
    provider_id: str = Field(..., description="Hospital/provider ID")
    beneficiary_id: str = Field(..., description="Patient ID")
    procedure_code: str = Field(..., description="Medical procedure code")
    diagnosis_code: str = Field(..., description="ICD-10 diagnosis code")
    claim_amount: float = Field(..., gt=0, description="Claimed amount in INR")
    admission_date: date
    discharge_date: date
    state_code: str = Field(..., min_length=2, max_length=2)
    district_code: str

    # Optional clinical details
    length_of_stay: Optional[int] = None
    icu_days: Optional[int] = None
    ventilator_days: Optional[int] = None

    @validator('discharge_date')
    def discharge_after_admission(cls, v, values):
        if 'admission_date' in values and v < values['admission_date']:
            raise ValueError('discharge_date must be >= admission_date')
        return v


class ClaimScoringRequest(BaseModel):
    """Request for claim scoring."""
    claims: List[ClaimInput] = Field(..., min_items=1, max_items=1000)
    include_explanations: bool = Field(False, description="Include SHAP explanations")
    include_evidence_card: bool = Field(False, description="Include investigator evidence")


class ClaimScoreResult(BaseModel):
    """Scoring result for a single claim."""
    claim_id: str
    fraud_probability: float = Field(..., ge=0, le=1)
    risk_tier: RiskTierEnum
    routing_decision: RoutingDecisionEnum
    confidence_interval: Optional[Dict[str, float]] = None
    top_risk_factors: Optional[List[Dict[str, Any]]] = None
    evidence_card: Optional[Dict[str, Any]] = None


class ClaimScoringResponse(BaseModel):
    """Response from claim scoring endpoint."""
    request_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    num_claims: int
    processing_time_ms: float
    results: List[ClaimScoreResult]
    summary: Dict[str, int] = Field(
        default_factory=dict,
        description="Count by risk tier"
    )


# =============================================================================
# PROVIDER RISK SCORING
# =============================================================================

class ProviderInput(BaseModel):
    """Provider input for risk scoring."""
    provider_id: str = Field(..., description="Hospital/provider ID")
    provider_name: Optional[str] = None
    provider_type: Optional[str] = None
    state_code: str
    district_code: str
    empanelment_date: Optional[date] = None
    bed_count: Optional[int] = None
    specialty_codes: Optional[List[str]] = None


class ProviderRiskRequest(BaseModel):
    """Request for provider risk scoring."""
    providers: List[ProviderInput] = Field(..., min_items=1, max_items=500)
    claims_data: Optional[List[Dict[str, Any]]] = Field(
        None,
        description="Historical claims for analysis (if not using stored data)"
    )
    include_peer_comparison: bool = Field(True, description="Include peer benchmarks")
    lookback_days: int = Field(365, description="Analysis period in days")


class ProviderScoreResult(BaseModel):
    """Risk score result for a single provider."""
    provider_id: str
    provider_name: Optional[str] = None
    risk_score_composite: float = Field(..., ge=0, le=1)
    risk_tier: RiskTierEnum
    component_scores: Dict[str, float] = Field(
        default_factory=dict,
        description="Breakdown by component (volume, amount, pattern, network)"
    )
    peer_percentile: Optional[float] = Field(None, ge=0, le=100)
    anomaly_flags: List[str] = Field(default_factory=list)
    expected_fraud_recovery: float = Field(0, description="Estimated recoverable amount")


class ProviderRiskResponse(BaseModel):
    """Response from provider risk endpoint."""
    request_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    num_providers: int
    processing_time_ms: float
    results: List[ProviderScoreResult]
    summary: Dict[str, Any] = Field(default_factory=dict)


# =============================================================================
# AUDIT OPTIMIZATION
# =============================================================================

class RegionalConstraint(BaseModel):
    """Regional coverage constraint."""
    region_id: str
    provider_ids: List[str]
    min_audits: int = Field(0, ge=0)
    max_audits: Optional[int] = None


class AuditOptimizationRequest(BaseModel):
    """Request for QUBO audit selection."""
    provider_scores: List[Dict[str, Any]] = Field(
        ...,
        description="Provider IDs with risk scores and expected recovery"
    )
    budget: float = Field(..., gt=0, description="Total audit budget in INR")
    capacity: int = Field(..., gt=0, description="Max investigations capacity")
    audit_costs: Optional[Dict[str, float]] = Field(
        None,
        description="Per-provider audit costs (default: uniform)"
    )
    regional_constraints: Optional[List[RegionalConstraint]] = None
    solver: SolverTypeEnum = Field(SolverTypeEnum.AUTO)
    time_limit_seconds: float = Field(60, gt=0, le=300)


class SelectedProvider(BaseModel):
    """Provider selected for audit."""
    provider_id: str
    risk_score: float
    expected_recovery: float
    audit_cost: float
    region_id: Optional[str] = None


class AuditOptimizationResponse(BaseModel):
    """Response from audit optimization endpoint."""
    request_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    solver_used: str
    solve_time_seconds: float
    is_feasible: bool
    objective_value: float = Field(..., description="Total expected recovery")

    # Selection details
    num_selected: int
    total_audit_cost: float
    budget_utilization: float = Field(..., ge=0, le=1)
    capacity_utilization: float = Field(..., ge=0, le=1)

    selected_providers: List[SelectedProvider]

    # Quantum metrics (if applicable)
    quantum_metrics: Optional[Dict[str, Any]] = Field(
        None,
        description="D-Wave solver statistics"
    )


# =============================================================================
# RING DISCOVERY
# =============================================================================

class RingDiscoveryRequest(BaseModel):
    """Request for QUBO ring discovery."""
    trigger_provider_id: str = Field(..., description="Suspicious provider to investigate")
    claims_data: Optional[List[Dict[str, Any]]] = Field(
        None,
        description="Claims data for graph construction"
    )
    subgraph_depth: int = Field(2, ge=1, le=3, description="BFS depth for subgraph")
    num_communities: int = Field(4, ge=2, le=10, description="Target community count")
    solver: SolverTypeEnum = Field(SolverTypeEnum.AUTO)
    time_limit_seconds: float = Field(60, gt=0, le=300)
    min_edge_weight: float = Field(1.0, ge=0, description="Minimum edge weight threshold")


class RingMember(BaseModel):
    """Member of a detected ring."""
    entity_id: str
    entity_type: str = Field(..., description="provider, beneficiary, or referrer")
    entity_name: Optional[str] = None
    community_id: int
    degree: int = Field(..., description="Number of connections")
    connection_strength: float = Field(..., description="Total edge weight")


class RingEvidence(BaseModel):
    """Evidence for a detected ring."""
    ring_id: int
    members: List[RingMember]
    internal_edges: int
    total_claims: int
    total_amount: float
    cohesion_score: float = Field(..., ge=0, le=1)
    evidence_summary: str


class RingDiscoveryResponse(BaseModel):
    """Response from ring discovery endpoint."""
    request_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    solver_used: str
    solve_time_seconds: float

    # Graph statistics
    subgraph_nodes: int
    subgraph_edges: int

    # Modularity result
    modularity_score: float
    num_communities: int

    # Ring details
    rings_detected: List[RingEvidence]
    trigger_community_id: int
    trigger_ring: Optional[RingEvidence] = None

    # Quantum metrics
    quantum_metrics: Optional[Dict[str, Any]] = None


# =============================================================================
# BATCH PROCESSING
# =============================================================================

class BatchJobRequest(BaseModel):
    """Request to submit a batch processing job."""
    job_type: str = Field(..., description="claim_scoring, provider_risk, audit, ring")
    input_file_path: Optional[str] = None
    input_data: Optional[List[Dict[str, Any]]] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)
    callback_url: Optional[str] = Field(None, description="Webhook for completion")


class BatchJobStatus(BaseModel):
    """Batch job status response."""
    job_id: str
    job_type: str
    status: str = Field(..., description="queued, running, completed, failed")
    progress_pct: float = Field(0, ge=0, le=100)
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result_summary: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None


# =============================================================================
# BENCHMARK
# =============================================================================

class BenchmarkRequest(BaseModel):
    """Request to run solver benchmarks."""
    problem_type: str = Field(..., description="audit_selection or ring_discovery")
    problem_size: int = Field(..., gt=0, description="Number of variables")
    num_runs: int = Field(10, ge=1, le=50)
    solvers: List[SolverTypeEnum] = Field(
        default_factory=lambda: [SolverTypeEnum.DWAVE_CQM, SolverTypeEnum.ORTOOLS]
    )


class BenchmarkResponse(BaseModel):
    """Benchmark results response."""
    request_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    problem_type: str
    problem_size: int
    num_runs: int

    solver_results: Dict[str, Dict[str, float]] = Field(
        default_factory=dict,
        description="Stats per solver"
    )
    comparison_metrics: Dict[str, Any] = Field(default_factory=dict)
    prd_criteria_met: Dict[str, bool] = Field(default_factory=dict)
