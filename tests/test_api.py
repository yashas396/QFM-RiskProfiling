"""
PM-JAY Risk Profiling Engine - API Tests

Tests for FastAPI endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from datetime import date

from src.api.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestHealthEndpoints:
    """Tests for health check endpoints."""

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "quantum_available" in data

    def test_readiness_probe(self, client):
        """Test readiness probe."""
        response = client.get("/api/v1/ready")
        assert response.status_code == 200
        assert response.json()["status"] == "ready"

    def test_liveness_probe(self, client):
        """Test liveness probe."""
        response = client.get("/api/v1/live")
        assert response.status_code == 200
        assert response.json()["status"] == "live"


class TestClaimScoringEndpoint:
    """Tests for claim scoring endpoint."""

    def test_score_single_claim(self, client):
        """Test scoring a single claim."""
        request = {
            "claims": [
                {
                    "claim_id": "CLM-TEST-001",
                    "provider_id": "HOSP-MH-001",
                    "beneficiary_id": "BEN-001",
                    "procedure_code": "CABG",
                    "diagnosis_code": "I25.1",
                    "claim_amount": 150000,
                    "admission_date": "2024-01-01",
                    "discharge_date": "2024-01-05",
                    "state_code": "MH",
                    "district_code": "MUM"
                }
            ],
            "include_explanations": False
        }

        response = client.post("/api/v1/claims/score", json=request)
        assert response.status_code == 200

        data = response.json()
        assert "results" in data
        assert len(data["results"]) == 1
        assert "fraud_probability" in data["results"][0]
        assert "risk_tier" in data["results"][0]

    def test_score_multiple_claims(self, client):
        """Test scoring multiple claims."""
        claims = []
        for i in range(5):
            claims.append({
                "claim_id": f"CLM-TEST-{i:03d}",
                "provider_id": f"HOSP-MH-{i:03d}",
                "beneficiary_id": f"BEN-{i:03d}",
                "procedure_code": "CABG",
                "diagnosis_code": "I25.1",
                "claim_amount": 100000 + i * 10000,
                "admission_date": "2024-01-01",
                "discharge_date": "2024-01-05",
                "state_code": "MH",
                "district_code": "MUM"
            })

        request = {"claims": claims}
        response = client.post("/api/v1/claims/score", json=request)

        assert response.status_code == 200
        data = response.json()
        assert data["num_claims"] == 5

    def test_invalid_claim_data(self, client):
        """Test with invalid claim data."""
        request = {
            "claims": [
                {
                    "claim_id": "CLM-TEST-001"
                    # Missing required fields
                }
            ]
        }

        response = client.post("/api/v1/claims/score", json=request)
        assert response.status_code == 422  # Validation error


class TestProviderRiskEndpoint:
    """Tests for provider risk endpoint."""

    def test_score_provider(self, client):
        """Test scoring a provider."""
        request = {
            "providers": [
                {
                    "provider_id": "HOSP-MH-001",
                    "state_code": "MH",
                    "district_code": "MUM"
                }
            ]
        }

        response = client.post("/api/v1/providers/risk", json=request)
        assert response.status_code == 200

        data = response.json()
        assert "results" in data
        assert len(data["results"]) == 1
        assert "risk_score_composite" in data["results"][0]


class TestAuditOptimizationEndpoint:
    """Tests for audit optimization endpoint."""

    def test_optimize_audit(self, client):
        """Test audit optimization."""
        request = {
            "provider_scores": [
                {"provider_id": f"HOSP-{i}", "risk_score_composite": 0.5 + i * 0.05, "expected_recovery": 100000 * (i + 1)}
                for i in range(10)
            ],
            "budget": 500000,
            "capacity": 5,
            "solver": "simulated_annealing"
        }

        response = client.post("/api/v1/audit/optimize", json=request)
        assert response.status_code == 200

        data = response.json()
        assert "selected_providers" in data
        assert "objective_value" in data
        assert data["num_selected"] <= 5


class TestRingDiscoveryEndpoint:
    """Tests for ring discovery endpoint."""

    def test_discover_ring(self, client):
        """Test ring discovery."""
        # Create sample claims data
        claims_data = []
        for i in range(20):
            claims_data.append({
                "claim_id": f"CLM-{i}",
                "provider_id": f"HOSP-{i % 5}",
                "beneficiary_id": f"BEN-{i % 8}",
                "claim_amount": 100000
            })

        request = {
            "trigger_provider_id": "HOSP-0",
            "claims_data": claims_data,
            "subgraph_depth": 1,
            "num_communities": 3,
            "solver": "louvain"
        }

        response = client.post("/api/v1/ring/discover", json=request)
        assert response.status_code == 200

        data = response.json()
        assert "modularity_score" in data
        assert "rings_detected" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
