"""
PM-JAY Risk Profiling Engine - Configuration Settings
Hybrid Quantum-Classical System Configuration

Reference: PRD Section 03 - Solution Architecture
"""

import os
from pathlib import Path
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


# ============================================
# Base Paths
# ============================================
ROOT_DIR = Path(__file__).parent.parent.parent
DATA_DIR = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"


# ============================================
# Environment Configuration
# ============================================
class EnvironmentSettings(BaseSettings):
    """Environment-specific settings loaded from .env file."""

    # Environment
    ENVIRONMENT: str = Field(default="development", description="deployment environment")
    DEBUG: bool = Field(default=True, description="debug mode flag")

    # Database
    DATABASE_URL: str = Field(
        default="postgresql://localhost:5432/pmjay_risk",
        description="PostgreSQL connection string"
    )

    # D-Wave Configuration
    DWAVE_API_TOKEN: Optional[str] = Field(default=None, description="D-Wave Leap API token")
    DWAVE_SOLVER: str = Field(default="hybrid_binary_quadratic_model_version2", description="D-Wave solver name")

    # API Configuration
    API_HOST: str = Field(default="0.0.0.0", description="API host")
    API_PORT: int = Field(default=8000, description="API port")
    API_WORKERS: int = Field(default=4, description="number of API workers")

    # Model Paths
    FRAUD_MODEL_PATH: str = Field(
        default=str(MODELS_DIR / "claim_fraud_model.pkl"),
        description="path to fraud model"
    )
    PROVIDER_MODEL_PATH: str = Field(
        default=str(MODELS_DIR / "provider_risk_model.pkl"),
        description="path to provider risk model"
    )

    class Config:
        env_file = ".env"
        extra = "allow"

    @property
    def api_version(self) -> str:
        """API version string."""
        return "1.0.0"

    @property
    def debug(self) -> bool:
        """Debug mode flag."""
        return self.DEBUG

    @property
    def model_path(self) -> str:
        """Path to fraud model."""
        return self.FRAUD_MODEL_PATH

    @property
    def cors_origins(self) -> List[str]:
        """CORS allowed origins."""
        if self.ENVIRONMENT == "production":
            return ["https://pmjay.gov.in", "https://api.pmjay.gov.in"]
        return ["*"]  # Allow all in development


# ============================================
# Model Configuration
# ============================================
class FraudModelConfig(BaseModel):
    """Configuration for Claim Fraud Detection Model.

    Reference: PRD Section 06 - Classical ML Pipeline
    """

    algorithm: str = "xgboost"
    n_estimators: int = 500
    max_depth: int = 6
    learning_rate: float = 0.05
    subsample: float = 0.8
    colsample_bytree: float = 0.8
    min_child_weight: int = 10
    scale_pos_weight: int = 10  # Handle class imbalance
    eval_metric: str = "aucpr"
    early_stopping_rounds: int = 50
    random_state: int = 42

    # Target Metrics (from PRD)
    target_pr_auc: float = 0.35
    target_recall_at_precision_30: float = 0.60
    target_brier_score: float = 0.15


class ProviderRiskConfig(BaseModel):
    """Configuration for Provider Risk Scoring Model.

    Reference: PRD Section 06.3 - Provider Risk Model
    """

    algorithm: str = "lightgbm"
    num_features: int = 80
    window_30d: bool = True
    window_90d: bool = True

    # Risk component weights
    weight_volume: float = 0.20
    weight_amount: float = 0.25
    weight_pattern: float = 0.30
    weight_network: float = 0.25

    # Risk tier thresholds
    high_risk_threshold: float = 0.70
    medium_risk_threshold: float = 0.40


# ============================================
# Quantum Module Configuration
# ============================================
class QUBOAuditSelectionConfig(BaseModel):
    """Configuration for QUBO Audit Selection Module.

    Reference: PRD Section 04.2 - QUBO Audit Selection
    """

    # Solver settings
    solver: str = "LeapHybridCQMSampler"
    fallback_solver: str = "gurobi"
    time_limit: int = 60  # seconds

    # Problem size limits
    max_hospitals: int = 10000
    max_regions: int = 100

    # Penalty coefficients for BQM fallback
    budget_penalty_multiplier: float = 1.5
    coverage_penalty_multiplier: float = 1.2
    capacity_penalty_multiplier: float = 1.5

    # Success criteria (from PRD)
    target_gap_vs_classical: float = 0.05  # < 5%
    target_time_to_solution: int = 60  # < 60 seconds
    target_stability: float = 0.02  # < 2% std dev


class QUBORingDiscoveryConfig(BaseModel):
    """Configuration for QUBO Ring Discovery Module.

    Reference: PRD Section 04.3 - QUBO Ring-Core Discovery
    """

    # Solver settings
    solver: str = "LeapHybridBQMSampler"
    fallback_solver: str = "louvain"
    time_limit: int = 60  # seconds

    # Graph settings
    max_nodes: int = 500
    default_depth: int = 2
    default_num_communities: int = 4

    # Penalty coefficient for one-hot constraint
    penalty_strength_multiplier: float = 2.0

    # Success criteria
    target_modularity: str = ">=louvain"


# ============================================
# Feature Configuration
# ============================================
class FeatureConfig(BaseModel):
    """Feature engineering configuration.

    Reference: PRD Section 06.2.2 - Feature Categories
    """

    temporal_features: List[str] = [
        "hour_of_day", "day_of_week", "is_weekend", "is_month_end",
        "days_since_last_claim", "claims_same_day", "claims_last_7d",
        "claims_last_30d", "claim_velocity_zscore"
    ]

    amount_features: List[str] = [
        "claim_amount", "claim_amount_log", "amount_zscore_provider",
        "amount_zscore_procedure", "amount_percentile_overall",
        "amount_percentile_provider", "amount_vs_package_rate"
    ]

    clinical_features: List[str] = [
        "length_of_stay", "los_zscore", "los_vs_procedure_median",
        "procedure_rarity_score", "procedure_frequency_provider",
        "diagnosis_procedure_match_score", "num_secondary_diagnoses",
        "chronic_condition_count", "age_procedure_compatibility"
    ]

    provider_context_features: List[str] = [
        "provider_claim_count_30d", "provider_total_amount_30d",
        "provider_avg_claim_amount", "provider_rejection_rate_30d",
        "provider_manual_review_rate", "provider_unique_procedures_30d",
        "provider_procedure_concentration", "provider_risk_score_current"
    ]

    beneficiary_context_features: List[str] = [
        "beneficiary_total_claims_12m", "beneficiary_unique_providers_12m",
        "beneficiary_claim_frequency", "beneficiary_amount_percentile",
        "beneficiary_anomaly_score"
    ]

    network_features: List[str] = [
        "provider_beneficiary_edge_count", "shared_beneficiary_with_flagged",
        "provider_degree_centrality", "provider_clustering_coefficient",
        "beneficiary_provider_diversity"
    ]

    @property
    def all_features(self) -> List[str]:
        """Return all features combined."""
        return (
            self.temporal_features +
            self.amount_features +
            self.clinical_features +
            self.provider_context_features +
            self.beneficiary_context_features +
            self.network_features
        )


# ============================================
# Routing Configuration
# ============================================
class RoutingConfig(BaseModel):
    """Claim routing decision configuration.

    Reference: PRD Section 06.2.4 - Routing Decision
    """

    auto_approve_threshold: float = 0.20
    manual_review_low_threshold: float = 0.50
    manual_review_high_threshold: float = 0.70

    routing_decisions: Dict[str, str] = {
        "very_low": "AUTO_APPROVE",
        "low": "AUTO_APPROVE",
        "medium": "MANUAL_REVIEW",
        "high": "MANUAL_REVIEW"
    }


# ============================================
# API Rate Limits
# ============================================
class RateLimitConfig(BaseModel):
    """API rate limiting configuration.

    Reference: PRD Section 07.9 - Rate Limits
    """

    claims_score: int = 100  # req/sec
    claims_score_batch: int = 10  # req/sec
    providers: int = 50  # req/sec
    optimization: int = 5  # req/min
    evidence: int = 20  # req/sec


# ============================================
# Reason Code Mapping
# ============================================
REASON_CODE_MAP: Dict[str, str] = {
    "amount_zscore_provider": "AMOUNT_ANOMALY",
    "claim_velocity_zscore": "HIGH_CLAIM_FREQUENCY",
    "procedure_rarity_score": "RARE_PROCEDURE",
    "los_zscore": "UNUSUAL_LENGTH_OF_STAY",
    "diagnosis_procedure_match_score": "DIAGNOSIS_MISMATCH",
    "provider_rejection_rate_30d": "HIGH_REJECTION_PROVIDER",
    "beneficiary_anomaly_score": "SUSPICIOUS_BENEFICIARY",
    "shared_beneficiary_with_flagged": "NETWORK_RISK",
    "provider_clustering_coefficient": "NETWORK_CLUSTER_ANOMALY",
    "provider_degree_centrality": "HIGH_NETWORK_CENTRALITY"
}


# ============================================
# Global Configuration Instance
# ============================================
settings = EnvironmentSettings()
fraud_model_config = FraudModelConfig()
provider_risk_config = ProviderRiskConfig()
qubo_audit_config = QUBOAuditSelectionConfig()
qubo_ring_config = QUBORingDiscoveryConfig()
feature_config = FeatureConfig()
routing_config = RoutingConfig()
rate_limit_config = RateLimitConfig()
