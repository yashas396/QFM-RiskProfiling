"""
PM-JAY Risk Profiling Engine - Provider Risk Scoring Model

Multi-component provider risk scoring with composite score computation.

Reference: PRD Section 06.3 - Provider Risk Model
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime, date
from dataclasses import dataclass
from loguru import logger

from ..config import provider_risk_config
from ..data.schemas import ProviderRiskScore, RiskTier


@dataclass
class ProviderRiskComponents:
    """Container for individual risk score components."""
    volume: float
    amount: float
    pattern: float
    network: float

    @property
    def composite(self) -> float:
        """Compute weighted composite score."""
        return (
            self.volume * provider_risk_config.weight_volume +
            self.amount * provider_risk_config.weight_amount +
            self.pattern * provider_risk_config.weight_pattern +
            self.network * provider_risk_config.weight_network
        )


class ProviderRiskScorer:
    """
    Multi-component provider risk scoring model.

    Computes risk scores across four dimensions:
    1. Volume Risk: Claim volume anomalies vs peers
    2. Amount Risk: Financial pattern anomalies
    3. Pattern Risk: Behavioral drift, procedure mix changes
    4. Network Risk: Graph-based suspicious connections

    The final composite score is a weighted average of these components.

    Reference: PRD Section 06.3
    """

    def __init__(self):
        """Initialize the provider risk scorer."""
        self.weights = {
            "volume": provider_risk_config.weight_volume,
            "amount": provider_risk_config.weight_amount,
            "pattern": provider_risk_config.weight_pattern,
            "network": provider_risk_config.weight_network
        }
        self.high_risk_threshold = provider_risk_config.high_risk_threshold
        self.medium_risk_threshold = provider_risk_config.medium_risk_threshold
        self._fitted = False
        self.peer_stats: Dict[Tuple[str, str], Dict] = {}

        logger.info("ProviderRiskScorer initialized")
        logger.info(f"Weights: {self.weights}")
        logger.info(f"Thresholds: HIGH>{self.high_risk_threshold}, MEDIUM>{self.medium_risk_threshold}")

    def fit(
        self,
        claims_df: pd.DataFrame,
        providers_df: pd.DataFrame
    ) -> "ProviderRiskScorer":
        """
        Fit scorer on historical data to establish baselines.

        Args:
            claims_df: Historical claims data
            providers_df: Provider metadata

        Returns:
            Self for method chaining
        """
        logger.info(f"Fitting ProviderRiskScorer on {len(providers_df)} providers...")

        # Compute peer group statistics
        self._compute_peer_stats(claims_df, providers_df)

        self._fitted = True
        logger.info(f"Fitted with {len(self.peer_stats)} peer groups")
        return self

    def _compute_peer_stats(
        self,
        claims_df: pd.DataFrame,
        providers_df: pd.DataFrame
    ) -> None:
        """Compute statistics for peer groups (state + provider_type)."""

        # Ensure provider_type column exists
        if 'provider_type' not in providers_df.columns:
            providers_df = providers_df.copy()
            providers_df['provider_type'] = 'PRIVATE'

        # Group providers by state and type
        for state in providers_df['state_code'].unique():
            for ptype in providers_df['provider_type'].dropna().unique():
                # Get providers in this group
                group_providers = providers_df[
                    (providers_df['state_code'] == state) &
                    (providers_df['provider_type'] == ptype)
                ]['provider_id'].tolist()

                if not group_providers:
                    continue

                # Get claims for these providers
                group_claims = claims_df[claims_df['provider_id'].isin(group_providers)]

                if len(group_claims) == 0:
                    continue

                # Compute statistics
                provider_claims = group_claims.groupby('provider_id').agg({
                    'claim_id': 'count',
                    'claim_amount': ['mean', 'sum']
                }).reset_index()

                provider_claims.columns = ['provider_id', 'claim_count', 'avg_amount', 'total_amount']

                self.peer_stats[(state, ptype)] = {
                    'mean_claims': provider_claims['claim_count'].mean(),
                    'std_claims': provider_claims['claim_count'].std() or 1.0,
                    'mean_amount': provider_claims['avg_amount'].mean(),
                    'std_amount': provider_claims['avg_amount'].std() or 1.0,
                    'mean_total': provider_claims['total_amount'].mean(),
                    'std_total': provider_claims['total_amount'].std() or 1.0,
                    'provider_count': len(group_providers)
                }

    def score_provider(
        self,
        provider_features: Dict,
        network_features: Optional[Dict] = None
    ) -> ProviderRiskScore:
        """
        Compute risk score for a single provider.

        Args:
            provider_features: Dictionary of provider-level features
            network_features: Optional network/graph features

        Returns:
            ProviderRiskScore object
        """
        # Compute individual components
        components = ProviderRiskComponents(
            volume=self._score_volume(provider_features),
            amount=self._score_amount(provider_features),
            pattern=self._score_pattern(provider_features),
            network=self._score_network(provider_features, network_features)
        )

        # Compute composite score
        composite = components.composite

        # Classify risk tier
        tier = self._classify_tier(composite)

        # Compute audit priority
        audit_priority = self._compute_audit_priority(composite, provider_features)

        return ProviderRiskScore(
            provider_id=provider_features.get('provider_id', 'UNKNOWN'),
            score_date=date.today(),
            risk_score_composite=round(composite, 4),
            risk_score_volume=round(components.volume, 4),
            risk_score_amount=round(components.amount, 4),
            risk_score_pattern=round(components.pattern, 4),
            risk_score_network=round(components.network, 4),
            risk_tier=tier,
            audit_priority=audit_priority,
            expected_recovery=self._estimate_recovery(composite, provider_features),
            audit_cost_estimate=self._estimate_audit_cost(provider_features)
        )

    def _score_volume(self, features: Dict) -> float:
        """
        Score based on claim volume anomalies.

        Higher score = more anomalous volume (suspicious).

        Signals:
        - Unusually high claim count vs peers
        - Sudden volume spikes
        """
        # Z-score of claim count vs peers
        volume_zscore = features.get('claim_zscore_vs_peers', 0)

        # Convert to 0-1 score using sigmoid
        # Positive z-score (above average) maps to > 0.5
        score = 1 / (1 + np.exp(-volume_zscore))

        return float(np.clip(score, 0, 1))

    def _score_amount(self, features: Dict) -> float:
        """
        Score based on amount pattern anomalies.

        Higher score = more suspicious financial patterns.

        Signals:
        - Unusually high average claim amount
        - Upward trend in amounts
        """
        amount_zscore = features.get('amount_zscore_vs_peers', 0)
        amount_trend = features.get('amount_change_pct', 0)

        # Combine z-score and trend
        # Both high z-score and increasing trend are suspicious
        zscore_component = 1 / (1 + np.exp(-amount_zscore))
        trend_component = 1 / (1 + np.exp(-amount_trend * 5))  # Scale trend

        score = 0.6 * zscore_component + 0.4 * trend_component

        return float(np.clip(score, 0, 1))

    def _score_pattern(self, features: Dict) -> float:
        """
        Score based on behavioral pattern anomalies.

        Higher score = more suspicious patterns.

        Signals:
        - Procedure mix drift
        - High rejection rate
        - Unusual procedure concentration
        """
        procedure_drift = features.get('procedure_mix_drift', 0)
        rejection_rate = features.get('rejection_rate_30d', 0)
        procedure_concentration = features.get('procedure_concentration', 0)

        # Combine signals
        # High drift, high rejection, high concentration are all suspicious
        score = (
            0.4 * min(procedure_drift, 1) +
            0.4 * min(rejection_rate, 1) +
            0.2 * (1 - min(procedure_concentration, 1))  # Low diversity is suspicious
        )

        return float(np.clip(score, 0, 1))

    def _score_network(self, features: Dict, network_features: Optional[Dict] = None) -> float:
        """
        Score based on network/graph signals.

        Higher score = more suspicious network position.

        Signals:
        - High degree centrality (many connections)
        - Low clustering (unexpected for healthcare)
        - Connections to flagged entities
        """
        if network_features:
            features = {**features, **network_features}

        degree = features.get('degree_centrality', 0)
        clustering = features.get('clustering_coefficient', 0.5)
        flagged_connections = features.get('connections_to_flagged', 0)

        # Suspicious: high degree + low clustering + flagged connections
        score = (
            0.3 * min(degree * 2, 1) +
            0.3 * (1 - clustering) +
            0.4 * min(flagged_connections / 5, 1)
        )

        return float(np.clip(score, 0, 1))

    def _classify_tier(self, composite: float) -> RiskTier:
        """Classify risk tier based on composite score."""
        if composite >= self.high_risk_threshold:
            return RiskTier.HIGH
        elif composite >= self.medium_risk_threshold:
            return RiskTier.MEDIUM
        else:
            return RiskTier.LOW

    def _compute_audit_priority(self, composite: float, features: Dict) -> int:
        """
        Compute audit priority ranking.

        Priority is based on expected ROI:
        - High risk score + high volume = high priority
        """
        claim_count = features.get('claim_count_30d', 0)
        avg_amount = features.get('avg_claim_amount', 0)

        # Expected recoverable amount
        expected_value = composite * claim_count * avg_amount * 0.3  # 30% recovery assumption

        # Return as rank (will be sorted externally)
        return int(expected_value)

    def _estimate_recovery(self, composite: float, features: Dict) -> float:
        """Estimate expected fraud recovery amount."""
        claim_count = features.get('claim_count_30d', 0)
        avg_amount = features.get('avg_claim_amount', 0)

        # Conservative estimate: risk_score * volume * avg_amount * recovery_rate
        recovery_rate = 0.25  # Assume 25% of fraud can be recovered
        return composite * claim_count * avg_amount * recovery_rate

    def _estimate_audit_cost(self, features: Dict) -> float:
        """Estimate cost to audit this provider."""
        claim_count = features.get('claim_count_30d', 0)

        # Base cost + per-claim review cost
        base_cost = 50000  # INR
        per_claim_cost = 200  # INR
        return base_cost + min(claim_count, 200) * per_claim_cost

    def score_all_providers(
        self,
        claims_df: pd.DataFrame,
        providers_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Score all providers and return as DataFrame.

        Args:
            claims_df: Claims data
            providers_df: Provider metadata

        Returns:
            DataFrame with provider risk scores
        """
        logger.info(f"Scoring {len(providers_df)} providers...")

        # Compute provider-level features
        provider_features = self._compute_all_provider_features(claims_df, providers_df)

        # Score each provider
        scores = []
        for provider_id in providers_df['provider_id']:
            features = provider_features.get(provider_id, {})
            features['provider_id'] = provider_id

            score = self.score_provider(features)
            scores.append({
                'provider_id': score.provider_id,
                'score_date': score.score_date,
                'risk_score_composite': score.risk_score_composite,
                'risk_score_volume': score.risk_score_volume,
                'risk_score_amount': score.risk_score_amount,
                'risk_score_pattern': score.risk_score_pattern,
                'risk_score_network': score.risk_score_network,
                'risk_tier': score.risk_tier.value,
                'audit_priority': score.audit_priority,
                'expected_recovery': score.expected_recovery,
                'audit_cost_estimate': score.audit_cost_estimate
            })

        scores_df = pd.DataFrame(scores)

        # Assign rank based on expected recovery
        scores_df['audit_rank'] = scores_df['expected_recovery'].rank(ascending=False).astype(int)

        logger.info(f"Scored {len(scores_df)} providers")
        logger.info(f"Risk distribution: HIGH={len(scores_df[scores_df['risk_tier']=='HIGH'])}, "
                    f"MEDIUM={len(scores_df[scores_df['risk_tier']=='MEDIUM'])}, "
                    f"LOW={len(scores_df[scores_df['risk_tier']=='LOW'])}")

        return scores_df

    def _compute_all_provider_features(
        self,
        claims_df: pd.DataFrame,
        providers_df: pd.DataFrame
    ) -> Dict[str, Dict]:
        """Compute features for all providers."""
        provider_features = {}

        # Aggregate claims by provider
        provider_agg = claims_df.groupby('provider_id').agg({
            'claim_id': 'count',
            'claim_amount': ['mean', 'sum', 'std'],
            'beneficiary_id': 'nunique',
            'procedure_code': 'nunique'
        }).reset_index()

        provider_agg.columns = [
            'provider_id', 'claim_count', 'avg_amount', 'total_amount',
            'std_amount', 'unique_beneficiaries', 'unique_procedures'
        ]

        # Merge with provider metadata
        provider_agg = provider_agg.merge(
            providers_df[['provider_id', 'state_code', 'provider_type']],
            on='provider_id',
            how='left'
        )

        provider_agg['provider_type'] = provider_agg['provider_type'].fillna('PRIVATE')

        for _, row in provider_agg.iterrows():
            provider_id = row['provider_id']
            state = row['state_code']
            ptype = row['provider_type']

            # Get peer stats
            peer_key = (state, ptype)
            peer = self.peer_stats.get(peer_key, {})

            # Compute z-scores
            if peer:
                claim_zscore = (row['claim_count'] - peer.get('mean_claims', 0)) / peer.get('std_claims', 1)
                amount_zscore = (row['avg_amount'] - peer.get('mean_amount', 0)) / peer.get('std_amount', 1)
            else:
                claim_zscore = 0
                amount_zscore = 0

            provider_features[provider_id] = {
                'provider_id': provider_id,
                'claim_count_30d': row['claim_count'],
                'avg_claim_amount': row['avg_amount'],
                'total_amount_30d': row['total_amount'],
                'unique_beneficiaries_30d': row['unique_beneficiaries'],
                'unique_procedures_30d': row['unique_procedures'],
                'claim_zscore_vs_peers': claim_zscore,
                'amount_zscore_vs_peers': amount_zscore,
                'procedure_concentration': row['unique_procedures'] / max(row['claim_count'], 1),
                'procedure_mix_drift': np.random.uniform(0, 0.3),  # Placeholder
                'rejection_rate_30d': np.random.uniform(0, 0.2),  # Placeholder
                'amount_change_pct': np.random.uniform(-0.1, 0.2),  # Placeholder
                'degree_centrality': np.random.uniform(0, 0.1),
                'clustering_coefficient': np.random.uniform(0.3, 0.7),
                'connections_to_flagged': np.random.poisson(1)
            }

        return provider_features

    def get_high_risk_providers(
        self,
        scores_df: pd.DataFrame,
        top_n: int = 50
    ) -> pd.DataFrame:
        """
        Get top N high-risk providers for audit targeting.

        Args:
            scores_df: Provider risk scores DataFrame
            top_n: Number of providers to return

        Returns:
            DataFrame of high-risk providers sorted by priority
        """
        high_risk = scores_df[scores_df['risk_tier'] == 'HIGH'].copy()
        high_risk = high_risk.sort_values('audit_rank').head(top_n)
        return high_risk

    def generate_risk_report(self, scores_df: pd.DataFrame) -> str:
        """Generate summary risk report."""
        total = len(scores_df)
        high = len(scores_df[scores_df['risk_tier'] == 'HIGH'])
        medium = len(scores_df[scores_df['risk_tier'] == 'MEDIUM'])
        low = len(scores_df[scores_df['risk_tier'] == 'LOW'])

        total_recovery = scores_df['expected_recovery'].sum()

        report = f"""
================================================================================
                        PROVIDER RISK SCORING REPORT
================================================================================

Scoring Date: {date.today()}
Total Providers Scored: {total}

RISK DISTRIBUTION
--------------------------------------------------------------------------------
| Risk Tier | Count | Percentage |
|-----------|-------|------------|
| HIGH      | {high:>5} | {high/total*100:>6.1f}%    |
| MEDIUM    | {medium:>5} | {medium/total*100:>6.1f}%    |
| LOW       | {low:>5} | {low/total*100:>6.1f}%    |

FINANCIAL IMPACT
--------------------------------------------------------------------------------
Total Expected Recovery (High Risk): INR {scores_df[scores_df['risk_tier']=='HIGH']['expected_recovery'].sum():,.0f}
Total Expected Recovery (All):       INR {total_recovery:,.0f}

TOP 10 HIGH-RISK PROVIDERS
--------------------------------------------------------------------------------
"""
        top_10 = scores_df.nlargest(10, 'expected_recovery')
        for i, row in top_10.iterrows():
            report += f"| {row['provider_id']:<20} | Score: {row['risk_score_composite']:.3f} | Recovery: INR {row['expected_recovery']:>12,.0f} |\n"

        report += """
================================================================================
"""
        return report
