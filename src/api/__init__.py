"""
PM-JAY Risk Profiling Engine - API Module

FastAPI REST endpoints for claim scoring, audit optimization,
and ring discovery services.
"""

from .routes import router
from .schemas import (
    ClaimScoringRequest,
    ClaimScoringResponse,
    ProviderRiskRequest,
    ProviderRiskResponse,
    AuditOptimizationRequest,
    AuditOptimizationResponse,
    RingDiscoveryRequest,
    RingDiscoveryResponse,
    HealthResponse
)
from .main import app

__all__ = [
    "app",
    "router",
    "ClaimScoringRequest",
    "ClaimScoringResponse",
    "ProviderRiskRequest",
    "ProviderRiskResponse",
    "AuditOptimizationRequest",
    "AuditOptimizationResponse",
    "RingDiscoveryRequest",
    "RingDiscoveryResponse",
    "HealthResponse"
]
