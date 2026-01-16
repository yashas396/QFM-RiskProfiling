"""
PM-JAY Risk Profiling Engine - Fraud Model Tests

Tests for claim fraud detection and provider risk scoring.
"""

import pytest
import numpy as np
import pandas as pd

from src.data.synthetic_data import SyntheticDataGenerator
from src.models.feature_engineering import FeatureEngineeringPipeline
from src.models.fraud_model import ClaimFraudModel
from src.models.provider_risk import ProviderRiskScorer
from src.evaluation.metrics import compute_classification_metrics


@pytest.fixture
def sample_dataset():
    """Generate sample dataset for testing."""
    generator = SyntheticDataGenerator(seed=42)
    return generator.generate_complete_dataset(num_providers=50, fraud_rate=0.05)


@pytest.fixture
def trained_model(sample_dataset):
    """Train a model for testing."""
    claims_df = sample_dataset["claims"]
    providers_df = sample_dataset["providers"]

    pipeline = FeatureEngineeringPipeline()
    features_df = pipeline.compute_all_features(claims_df, providers_df)

    y = claims_df["is_fraud"].values
    X = features_df.values

    model = ClaimFraudModel()
    model.train(X, y, X, y)  # Using same data for simplicity
    return model, X, y


class TestSyntheticDataGenerator:
    """Tests for synthetic data generation."""

    def test_generate_providers(self):
        """Test provider generation."""
        generator = SyntheticDataGenerator(seed=42)
        providers = generator._generate_providers(100)

        assert len(providers) == 100
        assert "provider_id" in providers.columns
        assert "provider_type" in providers.columns
        assert "state_code" in providers.columns

    def test_generate_complete_dataset(self, sample_dataset):
        """Test complete dataset generation."""
        assert "providers" in sample_dataset
        assert "beneficiaries" in sample_dataset
        assert "claims" in sample_dataset

        claims = sample_dataset["claims"]
        assert "claim_id" in claims.columns
        assert "is_fraud" in claims.columns
        assert "claim_amount" in claims.columns

    def test_fraud_rate(self, sample_dataset):
        """Test fraud rate is approximately as specified."""
        claims = sample_dataset["claims"]
        actual_fraud_rate = claims["is_fraud"].mean()
        # Allow some variance due to small sample
        assert 0.01 <= actual_fraud_rate <= 0.15


class TestFeatureEngineering:
    """Tests for feature engineering pipeline."""

    def test_compute_features(self, sample_dataset):
        """Test feature computation."""
        claims_df = sample_dataset["claims"]
        providers_df = sample_dataset["providers"]

        pipeline = FeatureEngineeringPipeline()
        features = pipeline.compute_all_features(claims_df, providers_df)

        assert len(features) == len(claims_df)
        assert features.shape[1] > 0
        assert not features.isnull().all().all()

    def test_feature_names(self, sample_dataset):
        """Test that expected features are present."""
        claims_df = sample_dataset["claims"]
        providers_df = sample_dataset["providers"]

        pipeline = FeatureEngineeringPipeline()
        features = pipeline.compute_all_features(claims_df, providers_df)

        assert "claim_amount" in features.columns or features.shape[1] > 5


class TestClaimFraudModel:
    """Tests for fraud detection model."""

    def test_model_initialization(self):
        """Test model can be initialized."""
        model = ClaimFraudModel()
        assert model is not None
        assert model.model is None  # Not trained yet

    def test_model_training(self, trained_model):
        """Test model training."""
        model, X, y = trained_model
        assert model.model is not None
        assert model.is_fitted

    def test_model_prediction(self, trained_model):
        """Test model prediction."""
        model, X, y = trained_model
        predictions = model.predict_proba(X)

        assert len(predictions) == len(X)
        assert all(0 <= p <= 1 for p in predictions)

    def test_model_metrics(self, trained_model):
        """Test that model produces reasonable metrics."""
        model, X, y = trained_model
        y_proba = model.predict_proba(X)

        metrics = compute_classification_metrics(y, y_proba)

        # Should be better than random
        assert metrics.roc_auc >= 0.5
        assert 0 <= metrics.brier_score <= 1


class TestProviderRiskScorer:
    """Tests for provider risk scoring."""

    def test_scorer_initialization(self):
        """Test scorer can be initialized."""
        scorer = ProviderRiskScorer()
        assert scorer is not None

    def test_score_all_providers(self, sample_dataset):
        """Test provider scoring."""
        claims_df = sample_dataset["claims"]
        providers_df = sample_dataset["providers"]

        scorer = ProviderRiskScorer()
        scores_df = scorer.score_all_providers(claims_df, providers_df)

        assert len(scores_df) == len(providers_df)
        assert "risk_score_composite" in scores_df.columns
        assert all(0 <= s <= 1 for s in scores_df["risk_score_composite"])

    def test_risk_tier_assignment(self, sample_dataset):
        """Test risk tier assignment."""
        claims_df = sample_dataset["claims"]
        providers_df = sample_dataset["providers"]

        scorer = ProviderRiskScorer()
        scores_df = scorer.score_all_providers(claims_df, providers_df)

        assert "risk_tier" in scores_df.columns
        valid_tiers = {"low", "medium", "high", "critical"}
        assert all(t in valid_tiers for t in scores_df["risk_tier"])


class TestEvaluationMetrics:
    """Tests for evaluation metrics."""

    def test_classification_metrics(self):
        """Test classification metrics computation."""
        y_true = np.array([0, 0, 1, 1, 0, 1, 0, 0, 1, 1])
        y_proba = np.array([0.1, 0.2, 0.8, 0.7, 0.3, 0.6, 0.2, 0.1, 0.9, 0.5])

        metrics = compute_classification_metrics(y_true, y_proba)

        assert 0 <= metrics.roc_auc <= 1
        assert 0 <= metrics.pr_auc <= 1
        assert 0 <= metrics.brier_score <= 1
        assert metrics.true_positives + metrics.false_negatives == sum(y_true)

    def test_perfect_predictions(self):
        """Test metrics with perfect predictions."""
        y_true = np.array([0, 0, 1, 1])
        y_proba = np.array([0.0, 0.0, 1.0, 1.0])

        metrics = compute_classification_metrics(y_true, y_proba, threshold=0.5)

        assert metrics.roc_auc == 1.0
        assert metrics.precision == 1.0
        assert metrics.recall == 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
