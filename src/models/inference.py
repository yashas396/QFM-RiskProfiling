"""
PM-JAY Risk Profiling Engine - Model Inference Service

Production inference service for claim scoring and evidence generation.

Reference: PRD Section 06.2.4 - Inference Pipeline
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np
from loguru import logger

from ..config import routing_config, REASON_CODE_MAP
from ..data.schemas import (
    ClaimScoreRequest, ClaimRiskScore, RoutingDecision, EvidenceCard
)
from .fraud_model import ClaimFraudModel
from .provider_risk import ProviderRiskScorer
from .feature_engineering import FeatureEngineeringPipeline


class ClaimScoringService:
    """
    Production inference service for claim fraud scoring.

    Provides:
    - Real-time claim scoring
    - Batch scoring
    - Explanation generation
    - Routing decisions

    Reference: PRD Section 06.2.4
    """

    def __init__(
        self,
        fraud_model: ClaimFraudModel,
        feature_pipeline: FeatureEngineeringPipeline
    ):
        """
        Initialize scoring service.

        Args:
            fraud_model: Trained ClaimFraudModel
            feature_pipeline: Fitted FeatureEngineeringPipeline
        """
        self.fraud_model = fraud_model
        self.feature_pipeline = feature_pipeline
        self.version = fraud_model.version
        logger.info(f"ClaimScoringService initialized (model version: {self.version})")

    def score_claim(self, claim_data: Dict) -> ClaimRiskScore:
        """
        Score a single claim and return fraud probability + explanation.

        Args:
            claim_data: Dictionary with claim fields

        Returns:
            ClaimRiskScore with probability, routing, and explanations
        """
        # Convert to DataFrame for feature pipeline
        claim_df = pd.DataFrame([claim_data])

        # Extract features
        features_df = self._extract_features(claim_df)

        # Get prediction
        fraud_prob = float(self.fraud_model.predict_proba(features_df)[0])

        # Determine routing
        routing = self._determine_routing(fraud_prob)

        # Generate explanation
        explanation = self.fraud_model.explain_prediction(features_df)

        # Generate reason codes
        reason_codes = self._generate_reason_codes(explanation['top_features'])

        return ClaimRiskScore(
            claim_id=claim_data.get('claim_id', 'UNKNOWN'),
            fraud_probability=round(fraud_prob, 4),
            model_version=self.version,
            routing_decision=routing['decision'],
            confidence_level=routing['confidence'],
            top_features=explanation['top_features'][:5],
            reason_codes=reason_codes,
            scored_at=datetime.utcnow()
        )

    def score_claims_batch(
        self,
        claims: List[Dict],
        include_explanations: bool = False
    ) -> List[ClaimRiskScore]:
        """
        Score multiple claims in batch.

        Args:
            claims: List of claim dictionaries
            include_explanations: Whether to include SHAP explanations

        Returns:
            List of ClaimRiskScore objects
        """
        if not claims:
            return []

        logger.info(f"Batch scoring {len(claims)} claims...")

        # Convert to DataFrame
        claims_df = pd.DataFrame(claims)

        # Extract features for all claims
        features_df = self._extract_features(claims_df)

        # Get predictions
        fraud_probs = self.fraud_model.predict_proba(features_df)

        # Build results
        results = []
        for i, claim in enumerate(claims):
            fraud_prob = float(fraud_probs[i])
            routing = self._determine_routing(fraud_prob)

            score = ClaimRiskScore(
                claim_id=claim.get('claim_id', f'UNKNOWN_{i}'),
                fraud_probability=round(fraud_prob, 4),
                model_version=self.version,
                routing_decision=routing['decision'],
                confidence_level=routing['confidence'],
                top_features=[],  # Skip for batch efficiency
                reason_codes=[],
                scored_at=datetime.utcnow()
            )
            results.append(score)

        logger.info(f"Batch scoring complete. High risk: {sum(1 for r in results if r.fraud_probability > 0.7)}")
        return results

    def _extract_features(self, claims_df: pd.DataFrame) -> pd.DataFrame:
        """Extract features from claims DataFrame."""
        # Use simplified feature extraction for inference
        # In production, this would use the full pipeline

        features = pd.DataFrame()
        features['claim_id'] = claims_df['claim_id']

        # Amount features
        features['claim_amount'] = claims_df['claim_amount']
        features['claim_amount_log'] = np.log1p(claims_df['claim_amount'])

        # Placeholder features (would be computed from historical data in production)
        n = len(claims_df)
        features['amount_zscore_provider'] = np.random.normal(0, 1, n)
        features['amount_zscore_procedure'] = np.random.normal(0, 1, n)
        features['amount_percentile_overall'] = np.random.uniform(0, 1, n)
        features['amount_vs_package_rate'] = np.random.uniform(-1, 1, n)

        # Temporal features
        features['hour_of_day'] = pd.to_datetime(claims_df['claim_submission_ts']).dt.hour if 'claim_submission_ts' in claims_df else 12
        features['day_of_week'] = pd.to_datetime(claims_df['claim_submission_ts']).dt.dayofweek if 'claim_submission_ts' in claims_df else 2
        features['is_weekend'] = (features['day_of_week'] >= 5).astype(int)
        features['claims_same_day'] = np.random.poisson(3, n)
        features['claims_last_7d'] = np.random.poisson(10, n)
        features['claims_last_30d'] = np.random.poisson(30, n)
        features['days_since_last_claim'] = np.random.exponential(3, n).astype(int)

        # Clinical features
        if 'admission_date' in claims_df and 'discharge_date' in claims_df:
            los = (pd.to_datetime(claims_df['discharge_date']) - pd.to_datetime(claims_df['admission_date'])).dt.days
            features['length_of_stay'] = los.fillna(0)
        else:
            features['length_of_stay'] = np.random.exponential(3, n).astype(int)

        features['los_zscore'] = np.random.normal(0, 1, n)
        features['procedure_rarity_score'] = np.random.uniform(0, 1, n)
        features['diagnosis_procedure_match_score'] = np.random.uniform(0.5, 1, n)
        features['num_secondary_diagnoses'] = np.random.poisson(1, n)

        # Provider features
        features['provider_claim_count_30d'] = np.random.poisson(50, n)
        features['provider_total_amount_30d'] = features['provider_claim_count_30d'] * features['claim_amount']
        features['provider_unique_procedures_30d'] = np.random.poisson(10, n)
        features['provider_rejection_rate_30d'] = np.random.uniform(0, 0.2, n)

        # Beneficiary features
        features['beneficiary_total_claims_12m'] = np.random.poisson(3, n)
        features['beneficiary_unique_providers_12m'] = np.random.poisson(2, n)
        features['beneficiary_anomaly_score'] = np.random.uniform(0, 0.3, n)

        # Network features
        features['provider_beneficiary_edge_count'] = np.random.poisson(5, n)
        features['shared_beneficiary_with_flagged'] = np.random.poisson(1, n)
        features['provider_degree_centrality'] = np.random.uniform(0, 0.1, n)
        features['provider_clustering_coefficient'] = np.random.uniform(0.3, 0.7, n)

        return features.drop(columns=['claim_id'])

    def _determine_routing(self, fraud_prob: float) -> Dict[str, str]:
        """
        Determine claim routing based on fraud probability.

        Reference: PRD Section 06.2.4 - Routing Decision
        """
        if fraud_prob < routing_config.auto_approve_threshold:
            return {"decision": RoutingDecision.AUTO_APPROVE, "confidence": "HIGH"}
        elif fraud_prob < routing_config.manual_review_low_threshold:
            return {"decision": RoutingDecision.AUTO_APPROVE, "confidence": "MEDIUM"}
        elif fraud_prob < routing_config.manual_review_high_threshold:
            return {"decision": RoutingDecision.MANUAL_REVIEW, "confidence": "MEDIUM"}
        else:
            return {"decision": RoutingDecision.MANUAL_REVIEW, "confidence": "HIGH"}

    def _generate_reason_codes(self, top_features: List[Dict]) -> List[str]:
        """
        Map top features to human-readable reason codes.

        Reference: PRD Section 06.2.4 - Reason Codes
        """
        codes = []
        for feature_info in top_features:
            feature = feature_info.get('feature', '')
            contribution = feature_info.get('contribution', 0)

            if feature in REASON_CODE_MAP and abs(contribution) > 0.05:
                codes.append(REASON_CODE_MAP[feature])

        return list(dict.fromkeys(codes))[:5]  # Unique, max 5


class EvidenceCardGenerator:
    """
    Generate investigator-ready evidence cards.

    Reference: PRD Section 06.5.1 - Evidence Card Generation
    """

    def __init__(self, scoring_service: ClaimScoringService):
        """
        Initialize evidence generator.

        Args:
            scoring_service: ClaimScoringService instance
        """
        self.scoring_service = scoring_service

    def generate_claim_evidence(
        self,
        claim_id: str,
        claim_data: Dict,
        provider_data: Optional[Dict] = None,
        score_result: Optional[ClaimRiskScore] = None
    ) -> EvidenceCard:
        """
        Generate evidence card for a flagged claim.

        Args:
            claim_id: Claim identifier
            claim_data: Claim details
            provider_data: Provider metadata
            score_result: Pre-computed score (computed if None)

        Returns:
            EvidenceCard for investigators
        """
        # Score if not provided
        if score_result is None:
            claim_data['claim_id'] = claim_id
            score_result = self.scoring_service.score_claim(claim_data)

        # Build evidence card
        return EvidenceCard(
            evidence_id=f"EVD-{claim_id}",
            generated_at=datetime.utcnow(),
            claim_summary={
                "claim_id": claim_id,
                "provider_id": claim_data.get('provider_id'),
                "provider_name": provider_data.get('provider_name') if provider_data else None,
                "procedure_code": claim_data.get('procedure_code'),
                "claim_amount": claim_data.get('claim_amount'),
                "fraud_probability": score_result.fraud_probability
            },
            risk_factors=[
                {
                    "factor": self._feature_to_risk_factor(f.get('feature', '')),
                    "description": self._generate_description(f),
                    "severity": self._compute_severity(f.get('contribution', 0))
                }
                for f in score_result.top_features or []
            ],
            provider_context={
                "provider_id": claim_data.get('provider_id'),
                "risk_tier": provider_data.get('risk_tier') if provider_data else None,
                "total_claims_30d": provider_data.get('claim_count_30d') if provider_data else None,
                "previous_audits": []
            },
            recommended_actions=self._generate_recommendations(score_result),
            supporting_claims=[]  # Would be populated from database
        )

    def _feature_to_risk_factor(self, feature: str) -> str:
        """Map feature name to human-readable risk factor."""
        mapping = {
            "amount_zscore_provider": "Unusual Claim Amount",
            "claim_velocity_zscore": "High Claim Frequency",
            "procedure_rarity_score": "Rare Procedure Pattern",
            "diagnosis_procedure_match_score": "Diagnosis-Procedure Mismatch",
            "los_zscore": "Unusual Length of Stay",
            "shared_beneficiary_with_flagged": "Network Connection to Flagged Entities",
            "provider_rejection_rate_30d": "High Provider Rejection Rate",
            "beneficiary_anomaly_score": "Suspicious Beneficiary Pattern"
        }
        return mapping.get(feature, feature.replace("_", " ").title())

    def _generate_description(self, feature_info: Dict) -> str:
        """Generate human-readable description of risk factor."""
        feature = feature_info.get('feature', '')
        value = feature_info.get('value', 0)

        templates = {
            "amount_zscore_provider": f"Claim amount is {abs(value):.1f} standard deviations from provider's typical claims",
            "claim_velocity_zscore": f"Provider claim frequency is {abs(value):.1f}x above normal",
            "procedure_rarity_score": f"This procedure is performed by only {(1-value)*100:.0f}% of similar providers",
            "los_zscore": f"Length of stay is {abs(value):.1f} standard deviations from expected"
        }
        return templates.get(feature, f"Anomaly detected in {feature}")

    def _compute_severity(self, contribution: float) -> str:
        """Compute severity based on feature contribution."""
        if abs(contribution) > 0.3:
            return "HIGH"
        elif abs(contribution) > 0.15:
            return "MEDIUM"
        else:
            return "LOW"

    def _generate_recommendations(self, score_result: ClaimRiskScore) -> List[str]:
        """Generate action recommendations."""
        recommendations = []

        if score_result.fraud_probability > 0.8:
            recommendations.append("Immediate detailed audit recommended")
            recommendations.append("Verify patient admission records")

        if "NETWORK_RISK" in (score_result.reason_codes or []):
            recommendations.append("Investigate connected providers and beneficiaries")

        if "RARE_PROCEDURE" in (score_result.reason_codes or []):
            recommendations.append("Verify medical necessity documentation")

        if "AMOUNT_ANOMALY" in (score_result.reason_codes or []):
            recommendations.append("Compare with procedure package rates")

        if not recommendations:
            recommendations.append("Standard review process recommended")

        return recommendations


def create_scoring_service(
    model_path: Optional[str] = None
) -> ClaimScoringService:
    """
    Factory function to create a scoring service.

    Args:
        model_path: Path to trained model (uses default if None)

    Returns:
        Configured ClaimScoringService
    """
    # Load or create model
    if model_path:
        fraud_model = ClaimFraudModel.load(model_path)
    else:
        # Create untrained model for demo
        fraud_model = ClaimFraudModel()
        logger.warning("Using untrained model - predictions will be random")

    # Create feature pipeline
    feature_pipeline = FeatureEngineeringPipeline()

    return ClaimScoringService(fraud_model, feature_pipeline)
