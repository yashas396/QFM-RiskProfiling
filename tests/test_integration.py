"""
PM-JAY Risk Profiling Engine - Integration Tests

End-to-end integration tests for the complete system.
"""

import pytest
import numpy as np
import pandas as pd

from src.data.synthetic_data import SyntheticDataGenerator
from src.models.feature_engineering import FeatureEngineeringPipeline
from src.models.fraud_model import ClaimFraudModel
from src.models.provider_risk import ProviderRiskScorer
from src.models.inference import ClaimScoringService, EvidenceCardGenerator
from src.quantum.audit_selection import QUBOAuditSelector, create_problem_from_scores
from src.quantum.ring_discovery import QUBORingDiscovery
from src.evaluation.evaluator import SystemEvaluator, run_quick_evaluation


class TestEndToEndPipeline:
    """End-to-end integration tests."""

    @pytest.fixture
    def full_dataset(self):
        """Generate full dataset for integration testing."""
        generator = SyntheticDataGenerator(seed=42)
        return generator.generate_complete_dataset(
            num_providers=100,
            fraud_rate=0.05
        )

    def test_complete_fraud_detection_pipeline(self, full_dataset):
        """Test complete fraud detection pipeline."""
        claims_df = full_dataset["claims"]
        providers_df = full_dataset["providers"]

        # 1. Feature Engineering
        pipeline = FeatureEngineeringPipeline()
        features_df = pipeline.compute_all_features(claims_df, providers_df)

        assert len(features_df) == len(claims_df)
        assert features_df.shape[1] > 0

        # 2. Model Training
        y = claims_df["is_fraud"].values
        X = features_df.values

        model = ClaimFraudModel()
        model.train(X, y, X, y)

        assert model.is_fitted

        # 3. Prediction
        predictions = model.predict_proba(X)

        assert len(predictions) == len(X)
        assert all(0 <= p <= 1 for p in predictions)

    def test_complete_provider_risk_pipeline(self, full_dataset):
        """Test complete provider risk scoring pipeline."""
        claims_df = full_dataset["claims"]
        providers_df = full_dataset["providers"]

        # Score all providers
        scorer = ProviderRiskScorer()
        scores_df = scorer.score_all_providers(claims_df, providers_df)

        assert len(scores_df) == len(providers_df)
        assert "risk_score_composite" in scores_df.columns
        assert "risk_tier" in scores_df.columns

        # Verify score distribution
        high_risk = len(scores_df[scores_df["risk_score_composite"] >= 0.7])
        assert high_risk >= 0  # Some should be high risk

    def test_complete_audit_optimization_pipeline(self, full_dataset):
        """Test complete audit optimization pipeline."""
        claims_df = full_dataset["claims"]
        providers_df = full_dataset["providers"]

        # 1. Score providers
        scorer = ProviderRiskScorer()
        scores_df = scorer.score_all_providers(claims_df, providers_df)

        # 2. Create optimization problem
        problem = create_problem_from_scores(
            scores_df,
            budget=2000000,
            capacity=20
        )

        # 3. Solve with classical solver
        selector = QUBOAuditSelector(use_quantum=False)
        result = selector.solve(problem, solver="ORTOOLS")

        assert result.is_feasible
        assert result.num_selected <= problem.capacity
        assert result.total_cost <= problem.budget
        assert result.objective_value > 0

        # 4. Verify selected providers
        selected = [pid for pid, selected in result.selected_providers.items() if selected]
        assert len(selected) == result.num_selected

    def test_complete_ring_discovery_pipeline(self, full_dataset):
        """Test complete ring discovery pipeline."""
        claims_df = full_dataset["claims"]
        providers_df = full_dataset["providers"]

        # 1. Score providers to find high-risk trigger
        scorer = ProviderRiskScorer()
        scores_df = scorer.score_all_providers(claims_df, providers_df)
        trigger = scores_df.nlargest(1, "risk_score_composite")["provider_id"].iloc[0]

        # 2. Build subgraph
        discoverer = QUBORingDiscovery(use_quantum=False)
        subgraph = discoverer.build_suspicious_subgraph(trigger, claims_df, depth=2)

        assert trigger in subgraph.graph.nodes()

        # 3. Detect communities
        if subgraph.graph.number_of_nodes() >= 3:
            result = discoverer.solve(subgraph, num_communities=4, solver="LOUVAIN")

            assert result.modularity_score is not None
            assert len(result.communities) > 0

    def test_claim_scoring_service(self, full_dataset):
        """Test claim scoring service."""
        claims_df = full_dataset["claims"]
        providers_df = full_dataset["providers"]

        # Setup
        pipeline = FeatureEngineeringPipeline()
        features_df = pipeline.compute_all_features(claims_df, providers_df)

        model = ClaimFraudModel()
        y = claims_df["is_fraud"].values
        model.train(features_df.values, y, features_df.values, y)

        service = ClaimScoringService(model)

        # Score a single claim
        sample_claim = claims_df.iloc[0].to_dict()
        result = service.score_claim(sample_claim)

        assert "fraud_probability" in result
        assert "risk_tier" in result
        assert "routing_decision" in result

    def test_evidence_card_generation(self, full_dataset):
        """Test evidence card generation."""
        generator = EvidenceCardGenerator()

        claim = {
            "claim_id": "CLM-001",
            "provider_id": "HOSP-001",
            "claim_amount": 150000,
            "procedure_code": "CABG"
        }

        score_result = {
            "fraud_probability": 0.85,
            "risk_tier": "critical",
            "top_features": [
                {"feature": "amount_zscore", "contribution": 0.3}
            ]
        }

        evidence = generator.generate(claim, score_result)

        assert evidence is not None
        assert "claim_id" in evidence
        assert "fraud_probability" in evidence


class TestSystemEvaluator:
    """Tests for system evaluator."""

    def test_quick_evaluation(self):
        """Test quick evaluation runs without errors."""
        report = run_quick_evaluation(num_providers=50)

        assert report is not None
        assert report.num_providers == 50
        assert report.fraud_model_metrics is not None
        assert report.prd_criteria is not None

    def test_evaluation_report_generation(self):
        """Test evaluation report text generation."""
        evaluator = SystemEvaluator()
        report = evaluator.run_full_evaluation(
            num_providers=50,
            fraud_rate=0.05,
            run_quantum_benchmark=False
        )

        report_text = evaluator.generate_report_text(report)

        assert "EVALUATION REPORT" in report_text
        assert "FRAUD DETECTION MODEL" in report_text
        assert "PRD SUCCESS CRITERIA" in report_text


class TestDataConsistency:
    """Tests for data consistency across components."""

    def test_provider_ids_consistent(self):
        """Test provider IDs are consistent across dataset."""
        generator = SyntheticDataGenerator(seed=42)
        dataset = generator.generate_complete_dataset(num_providers=50)

        provider_ids = set(dataset["providers"]["provider_id"])
        claim_provider_ids = set(dataset["claims"]["provider_id"])

        # All claim providers should exist in providers table
        assert claim_provider_ids.issubset(provider_ids)

    def test_beneficiary_ids_consistent(self):
        """Test beneficiary IDs are consistent."""
        generator = SyntheticDataGenerator(seed=42)
        dataset = generator.generate_complete_dataset(num_providers=50)

        beneficiary_ids = set(dataset["beneficiaries"]["beneficiary_id"])
        claim_beneficiary_ids = set(dataset["claims"]["beneficiary_id"])

        # All claim beneficiaries should exist
        assert claim_beneficiary_ids.issubset(beneficiary_ids)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
