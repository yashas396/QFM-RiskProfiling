"""
PM-JAY Risk Profiling Engine - API Dependencies

FastAPI dependency injection for services and resources.
"""

from typing import Optional
from functools import lru_cache
import os
from loguru import logger

from ..models.fraud_model import ClaimFraudModel
from ..models.provider_risk import ProviderRiskScorer
from ..models.inference import ClaimScoringService, EvidenceCardGenerator
from ..quantum.audit_selection import QUBOAuditSelector
from ..quantum.ring_discovery import QUBORingDiscovery
from ..quantum.benchmarking import QuantumBenchmark
from ..config import settings


class ServiceContainer:
    """
    Container for all service instances.

    Provides lazy initialization and caching of expensive resources.
    """

    _instance: Optional["ServiceContainer"] = None

    def __init__(self):
        self._fraud_model: Optional[ClaimFraudModel] = None
        self._provider_scorer: Optional[ProviderRiskScorer] = None
        self._claim_service: Optional[ClaimScoringService] = None
        self._evidence_generator: Optional[EvidenceCardGenerator] = None
        self._audit_selector: Optional[QUBOAuditSelector] = None
        self._ring_discoverer: Optional[QUBORingDiscovery] = None
        self._benchmark: Optional[QuantumBenchmark] = None
        self._quantum_available: Optional[bool] = None

    @classmethod
    def get_instance(cls) -> "ServiceContainer":
        """Get singleton instance."""
        if cls._instance is None:
            cls._instance = ServiceContainer()
        return cls._instance

    @property
    def fraud_model(self) -> ClaimFraudModel:
        """Get fraud model instance."""
        if self._fraud_model is None:
            self._fraud_model = ClaimFraudModel()
            # Load pre-trained model if exists
            model_path = settings.model_path
            if model_path and os.path.exists(model_path):
                try:
                    self._fraud_model.load(model_path)
                    logger.info(f"Loaded fraud model from {model_path}")
                except Exception as e:
                    logger.warning(f"Could not load model: {e}")
        return self._fraud_model

    @property
    def provider_scorer(self) -> ProviderRiskScorer:
        """Get provider risk scorer instance."""
        if self._provider_scorer is None:
            self._provider_scorer = ProviderRiskScorer()
        return self._provider_scorer

    @property
    def claim_service(self) -> ClaimScoringService:
        """Get claim scoring service instance."""
        if self._claim_service is None:
            self._claim_service = ClaimScoringService(self.fraud_model)
        return self._claim_service

    @property
    def evidence_generator(self) -> EvidenceCardGenerator:
        """Get evidence card generator instance."""
        if self._evidence_generator is None:
            self._evidence_generator = EvidenceCardGenerator()
        return self._evidence_generator

    @property
    def audit_selector(self) -> QUBOAuditSelector:
        """Get QUBO audit selector instance."""
        if self._audit_selector is None:
            self._audit_selector = QUBOAuditSelector(
                use_quantum=self.quantum_available
            )
        return self._audit_selector

    @property
    def ring_discoverer(self) -> QUBORingDiscovery:
        """Get QUBO ring discoverer instance."""
        if self._ring_discoverer is None:
            self._ring_discoverer = QUBORingDiscovery(
                use_quantum=self.quantum_available
            )
        return self._ring_discoverer

    @property
    def benchmark(self) -> QuantumBenchmark:
        """Get benchmark framework instance."""
        if self._benchmark is None:
            self._benchmark = QuantumBenchmark()
        return self._benchmark

    @property
    def quantum_available(self) -> bool:
        """Check D-Wave availability."""
        if self._quantum_available is None:
            self._quantum_available = self._check_quantum()
        return self._quantum_available

    def _check_quantum(self) -> bool:
        """Check if D-Wave quantum solver is available."""
        try:
            from dwave.system import LeapHybridCQMSampler
            token = os.getenv("DWAVE_API_TOKEN")
            if not token:
                logger.info("DWAVE_API_TOKEN not set, quantum disabled")
                return False
            # Quick connectivity check
            sampler = LeapHybridCQMSampler()
            logger.info("D-Wave quantum solver available")
            return True
        except Exception as e:
            logger.info(f"D-Wave not available: {e}")
            return False

    def health_check(self) -> dict:
        """Perform health check on all services."""
        status = {
            "fraud_model": "healthy",
            "provider_scorer": "healthy",
            "audit_selector": "healthy",
            "ring_discoverer": "healthy",
            "quantum": "available" if self.quantum_available else "unavailable"
        }

        # Check model loaded
        if self._fraud_model is None or not self._fraud_model.model:
            status["fraud_model"] = "not_loaded"

        return status


@lru_cache()
def get_service_container() -> ServiceContainer:
    """Dependency injection for service container."""
    return ServiceContainer.get_instance()


def get_fraud_model() -> ClaimFraudModel:
    """Dependency injection for fraud model."""
    return get_service_container().fraud_model


def get_provider_scorer() -> ProviderRiskScorer:
    """Dependency injection for provider scorer."""
    return get_service_container().provider_scorer


def get_claim_service() -> ClaimScoringService:
    """Dependency injection for claim scoring service."""
    return get_service_container().claim_service


def get_evidence_generator() -> EvidenceCardGenerator:
    """Dependency injection for evidence generator."""
    return get_service_container().evidence_generator


def get_audit_selector() -> QUBOAuditSelector:
    """Dependency injection for QUBO audit selector."""
    return get_service_container().audit_selector


def get_ring_discoverer() -> QUBORingDiscovery:
    """Dependency injection for QUBO ring discoverer."""
    return get_service_container().ring_discoverer


def get_benchmark() -> QuantumBenchmark:
    """Dependency injection for benchmark framework."""
    return get_service_container().benchmark
