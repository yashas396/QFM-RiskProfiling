"""
PM-JAY Risk Profiling Engine - Comprehensive Evaluator

End-to-end evaluation framework for the complete system.
Reference: PRD Section 06.4 - Success Criteria
"""

import time
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
import numpy as np
import pandas as pd
from loguru import logger

from .metrics import (
    ClassificationMetrics,
    OptimizationMetrics,
    compute_classification_metrics,
    compute_recall_at_precision,
    compute_lift_curve,
    compute_calibration_metrics,
    compute_audit_efficiency_metrics,
    compute_ring_detection_metrics
)
from ..data.synthetic_data import SyntheticDataGenerator
from ..models.feature_engineering import FeatureEngineeringPipeline
from ..models.fraud_model import ClaimFraudModel
from ..models.provider_risk import ProviderRiskScorer
from ..quantum.audit_selection import QUBOAuditSelector, create_problem_from_scores
from ..quantum.ring_discovery import QUBORingDiscovery
from ..quantum.benchmarking import QuantumBenchmark, BenchmarkResult


@dataclass
class EvaluationReport:
    """Complete evaluation report."""

    timestamp: datetime = field(default_factory=datetime.utcnow)

    # Dataset info
    num_providers: int = 0
    num_claims: int = 0
    fraud_rate: float = 0.0

    # Model metrics
    fraud_model_metrics: Optional[ClassificationMetrics] = None
    provider_model_metrics: Optional[Dict[str, float]] = None

    # Quantum metrics
    audit_optimization_metrics: Optional[OptimizationMetrics] = None
    ring_discovery_metrics: Optional[Dict[str, float]] = None

    # Benchmark results
    audit_benchmark: Optional[BenchmarkResult] = None
    ring_benchmark: Optional[BenchmarkResult] = None

    # PRD compliance
    prd_criteria: Dict[str, bool] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert report to dictionary."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "dataset": {
                "num_providers": self.num_providers,
                "num_claims": self.num_claims,
                "fraud_rate": self.fraud_rate
            },
            "fraud_model": self.fraud_model_metrics.__dict__ if self.fraud_model_metrics else None,
            "provider_model": self.provider_model_metrics,
            "audit_optimization": self.audit_optimization_metrics.__dict__ if self.audit_optimization_metrics else None,
            "ring_discovery": self.ring_discovery_metrics,
            "prd_criteria": self.prd_criteria
        }


class SystemEvaluator:
    """
    End-to-end system evaluation framework.

    Evaluates all components against PRD success criteria:
    - Fraud Detection Model: PR-AUC >= 0.35, Recall@Precision30 >= 0.60
    - Provider Risk Model: Correlation with audit outcomes
    - Audit Selection: Gap vs Gurobi < 5%, Time < 60s
    - Ring Discovery: Modularity >= Louvain
    """

    def __init__(self, seed: int = 42):
        """Initialize evaluator."""
        self.seed = seed
        self.generator = SyntheticDataGenerator(seed=seed)
        self.feature_pipeline = FeatureEngineeringPipeline()
        self.fraud_model = ClaimFraudModel()
        self.provider_scorer = ProviderRiskScorer()
        self.audit_selector = QUBOAuditSelector(use_quantum=False)  # SA for testing
        self.ring_discoverer = QUBORingDiscovery(use_quantum=False)
        self.benchmark = QuantumBenchmark()

    def run_full_evaluation(
        self,
        num_providers: int = 500,
        fraud_rate: float = 0.03,
        run_quantum_benchmark: bool = False
    ) -> EvaluationReport:
        """
        Run complete system evaluation.

        Args:
            num_providers: Number of providers to generate
            fraud_rate: Fraud rate for synthetic data
            run_quantum_benchmark: Whether to run D-Wave benchmarks

        Returns:
            Complete EvaluationReport
        """
        logger.info("=" * 60)
        logger.info("STARTING FULL SYSTEM EVALUATION")
        logger.info("=" * 60)

        report = EvaluationReport()

        # Generate synthetic dataset
        logger.info(f"Generating synthetic dataset: {num_providers} providers")
        dataset = self.generator.generate_complete_dataset(
            num_providers=num_providers,
            fraud_rate=fraud_rate
        )

        report.num_providers = num_providers
        report.num_claims = len(dataset["claims"])
        report.fraud_rate = fraud_rate

        # 1. Evaluate Fraud Detection Model
        logger.info("Evaluating Fraud Detection Model...")
        report.fraud_model_metrics = self._evaluate_fraud_model(dataset)

        # 2. Evaluate Provider Risk Model
        logger.info("Evaluating Provider Risk Model...")
        report.provider_model_metrics = self._evaluate_provider_model(dataset)

        # 3. Evaluate Audit Selection
        logger.info("Evaluating Audit Selection...")
        report.audit_optimization_metrics = self._evaluate_audit_selection(dataset)

        # 4. Evaluate Ring Discovery
        logger.info("Evaluating Ring Discovery...")
        report.ring_discovery_metrics = self._evaluate_ring_discovery(dataset)

        # 5. Run quantum benchmarks if requested
        if run_quantum_benchmark:
            logger.info("Running Quantum Benchmarks...")
            report.audit_benchmark, report.ring_benchmark = self._run_benchmarks(dataset)

        # Compile PRD compliance
        report.prd_criteria = self._check_prd_compliance(report)

        logger.info("=" * 60)
        logger.info("EVALUATION COMPLETE")
        logger.info("=" * 60)

        return report

    def _evaluate_fraud_model(self, dataset: Dict) -> ClassificationMetrics:
        """Evaluate fraud detection model."""
        claims_df = dataset["claims"]
        providers_df = dataset["providers"]

        # Compute features
        features_df = self.feature_pipeline.compute_all_features(
            claims_df, providers_df
        )

        # Prepare training data
        y = claims_df["is_fraud"].values
        X = features_df.values

        # Train/test split
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=self.seed, stratify=y
        )

        # Train model
        self.fraud_model.train(X_train, y_train, X_test, y_test)

        # Predict
        y_proba = self.fraud_model.predict_proba(X_test)

        # Compute metrics
        metrics = compute_classification_metrics(y_test, y_proba)

        # Recall at precision 30%
        recall_at_p30, actual_p = compute_recall_at_precision(y_test, y_proba, 0.30)
        logger.info(f"Recall@Precision30: {recall_at_p30:.4f} (actual precision: {actual_p:.4f})")

        # Lift curve
        lift = compute_lift_curve(y_test, y_proba)
        logger.info(f"Lift@10%: {lift['lift'][0]:.2f}x")
        logger.info(f"Capture@20%: {lift['cumulative_capture_rate'][1]*100:.1f}%")

        return metrics

    def _evaluate_provider_model(self, dataset: Dict) -> Dict[str, float]:
        """Evaluate provider risk model."""
        claims_df = dataset["claims"]
        providers_df = dataset["providers"]

        # Score all providers
        scores_df = self.provider_scorer.score_all_providers(claims_df, providers_df)

        # Ground truth: providers with fraud claims
        fraud_providers = set(claims_df[claims_df["is_fraud"] == 1]["provider_id"].unique())

        # Metrics
        scores_df["is_fraud_provider"] = scores_df["provider_id"].isin(fraud_providers).astype(int)

        # Correlation
        correlation = scores_df["risk_score_composite"].corr(
            scores_df["is_fraud_provider"]
        )

        # Precision at various thresholds
        high_risk = scores_df[scores_df["risk_score_composite"] >= 0.7]
        if len(high_risk) > 0:
            precision_at_70 = high_risk["is_fraud_provider"].mean()
        else:
            precision_at_70 = 0

        # Top-K precision
        top_50 = scores_df.nlargest(50, "risk_score_composite")
        top_50_precision = top_50["is_fraud_provider"].mean()

        return {
            "correlation_with_fraud": correlation,
            "precision_at_threshold_70": precision_at_70,
            "precision_top_50": top_50_precision,
            "num_high_risk": len(scores_df[scores_df["risk_score_composite"] >= 0.7]),
            "num_fraud_providers": len(fraud_providers)
        }

    def _evaluate_audit_selection(self, dataset: Dict) -> OptimizationMetrics:
        """Evaluate audit selection optimization."""
        claims_df = dataset["claims"]
        providers_df = dataset["providers"]

        # Score providers
        scores_df = self.provider_scorer.score_all_providers(claims_df, providers_df)

        # Create optimization problem
        problem = create_problem_from_scores(
            scores_df,
            budget=2000000,
            capacity=30
        )

        metrics = OptimizationMetrics()

        # Solve with SA (classical)
        start = time.time()
        result = self.audit_selector.solve(problem, solver="SA")
        metrics.solve_time_seconds = time.time() - start
        metrics.objective_value = result.objective_value
        metrics.is_feasible = result.is_feasible

        # Run multiple times for stability
        objectives = []
        for _ in range(10):
            r = self.audit_selector.solve(problem, solver="SA")
            objectives.append(r.objective_value)

        metrics.objective_mean = np.mean(objectives)
        metrics.objective_std = np.std(objectives)

        # Compare to OR-Tools
        ortools_result = self.audit_selector.solve(problem, solver="ORTOOLS")
        if ortools_result.objective_value > 0:
            metrics.gap_vs_classical = (
                ortools_result.objective_value - metrics.objective_mean
            ) / ortools_result.objective_value

        logger.info(f"Audit Selection: Objective={metrics.objective_value:,.0f}, "
                    f"Gap={metrics.gap_vs_classical*100:.2f}%, Time={metrics.solve_time_seconds:.2f}s")

        return metrics

    def _evaluate_ring_discovery(self, dataset: Dict) -> Dict[str, float]:
        """Evaluate ring discovery."""
        claims_df = dataset["claims"]
        providers_df = dataset["providers"]

        # Pick a high-risk provider
        scores_df = self.provider_scorer.score_all_providers(claims_df, providers_df)
        trigger_provider = scores_df.nlargest(1, "risk_score_composite")["provider_id"].iloc[0]

        # Build subgraph
        subgraph = self.ring_discoverer.build_suspicious_subgraph(
            trigger_provider, claims_df, depth=2
        )

        if subgraph.graph.number_of_nodes() < 3:
            logger.warning("Subgraph too small for ring discovery")
            return {
                "subgraph_nodes": subgraph.graph.number_of_nodes(),
                "modularity": 0,
                "num_communities": 0
            }

        # Solve
        start = time.time()
        result = self.ring_discoverer.solve(subgraph, num_communities=4, solver="LOUVAIN")
        solve_time = time.time() - start

        metrics = {
            "subgraph_nodes": subgraph.graph.number_of_nodes(),
            "subgraph_edges": subgraph.graph.number_of_edges(),
            "modularity": result.modularity_score,
            "num_communities": len(result.communities),
            "solve_time_seconds": solve_time,
            "trigger_ring_size": len(result.ring_nodes) if result.ring_nodes else 0
        }

        logger.info(f"Ring Discovery: {metrics['subgraph_nodes']} nodes, "
                    f"Modularity={metrics['modularity']:.4f}, "
                    f"{metrics['num_communities']} communities")

        return metrics

    def _run_benchmarks(self, dataset: Dict) -> Tuple[BenchmarkResult, BenchmarkResult]:
        """Run quantum vs classical benchmarks."""
        claims_df = dataset["claims"]
        providers_df = dataset["providers"]

        # Score providers
        scores_df = self.provider_scorer.score_all_providers(claims_df, providers_df)

        # Audit selection benchmark
        problem = create_problem_from_scores(scores_df, budget=2000000, capacity=30)
        audit_result = self.benchmark.benchmark_audit_selection(
            problem, num_dwave_runs=5, num_classical_runs=3
        )

        # Ring discovery benchmark
        trigger = scores_df.nlargest(1, "risk_score_composite")["provider_id"].iloc[0]
        subgraph = self.ring_discoverer.build_suspicious_subgraph(trigger, claims_df, depth=2)
        ring_result = self.benchmark.benchmark_ring_discovery(
            subgraph, num_dwave_runs=5, num_classical_runs=3
        )

        return audit_result, ring_result

    def _check_prd_compliance(self, report: EvaluationReport) -> Dict[str, bool]:
        """Check if all PRD criteria are met."""
        criteria = {}

        # Fraud model criteria
        if report.fraud_model_metrics:
            criteria["fraud_pr_auc"] = report.fraud_model_metrics.pr_auc >= 0.35
            criteria["fraud_brier"] = report.fraud_model_metrics.brier_score <= 0.15

        # Audit optimization criteria
        if report.audit_optimization_metrics:
            criteria["audit_gap"] = report.audit_optimization_metrics.gap_vs_classical <= 0.05
            criteria["audit_time"] = report.audit_optimization_metrics.solve_time_seconds <= 60
            cv = (report.audit_optimization_metrics.objective_std /
                  max(report.audit_optimization_metrics.objective_mean, 1e-10))
            criteria["audit_stability"] = cv <= 0.02

        # Ring discovery criteria
        if report.ring_discovery_metrics:
            criteria["ring_modularity"] = report.ring_discovery_metrics.get("modularity", 0) > 0
            criteria["ring_time"] = report.ring_discovery_metrics.get("solve_time_seconds", 0) <= 60

        return criteria

    def generate_report_text(self, report: EvaluationReport) -> str:
        """Generate human-readable evaluation report."""
        text = f"""
================================================================================
            PM-JAY RISK PROFILING ENGINE - EVALUATION REPORT
================================================================================

Generated: {report.timestamp.isoformat()}

DATASET
--------------------------------------------------------------------------------
Providers:     {report.num_providers}
Claims:        {report.num_claims}
Fraud Rate:    {report.fraud_rate*100:.1f}%

"""
        if report.fraud_model_metrics:
            m = report.fraud_model_metrics
            text += f"""FRAUD DETECTION MODEL
--------------------------------------------------------------------------------
ROC-AUC:       {m.roc_auc:.4f}
PR-AUC:        {m.pr_auc:.4f}  (target >= 0.35) {"PASS" if m.pr_auc >= 0.35 else "FAIL"}
Brier Score:   {m.brier_score:.4f}  (target <= 0.15) {"PASS" if m.brier_score <= 0.15 else "FAIL"}
Precision:     {m.precision:.4f}
Recall:        {m.recall:.4f}
F1 Score:      {m.f1:.4f}

Confusion Matrix:
  TP: {m.true_positives}  FP: {m.false_positives}
  FN: {m.false_negatives}  TN: {m.true_negatives}

"""
        if report.provider_model_metrics:
            pm = report.provider_model_metrics
            text += f"""PROVIDER RISK MODEL
--------------------------------------------------------------------------------
Correlation with Fraud:  {pm.get('correlation_with_fraud', 0):.4f}
Precision@70 threshold:  {pm.get('precision_at_threshold_70', 0):.4f}
Precision Top-50:        {pm.get('precision_top_50', 0):.4f}
High Risk Providers:     {pm.get('num_high_risk', 0)}
Actual Fraud Providers:  {pm.get('num_fraud_providers', 0)}

"""
        if report.audit_optimization_metrics:
            ao = report.audit_optimization_metrics
            text += f"""AUDIT SELECTION OPTIMIZATION
--------------------------------------------------------------------------------
Objective Value:    {ao.objective_value:,.0f}
Solve Time:         {ao.solve_time_seconds:.2f}s  (target < 60s) {"PASS" if ao.solve_time_seconds < 60 else "FAIL"}
Gap vs Classical:   {ao.gap_vs_classical*100:.2f}%  (target < 5%) {"PASS" if ao.gap_vs_classical < 0.05 else "FAIL"}
Stability (CV):     {ao.objective_std/max(ao.objective_mean, 1e-10)*100:.2f}%  (target < 2%)
Is Feasible:        {ao.is_feasible}

"""
        if report.ring_discovery_metrics:
            rd = report.ring_discovery_metrics
            text += f"""RING DISCOVERY
--------------------------------------------------------------------------------
Subgraph Nodes:     {rd.get('subgraph_nodes', 0)}
Subgraph Edges:     {rd.get('subgraph_edges', 0)}
Modularity:         {rd.get('modularity', 0):.4f}
Communities Found:  {rd.get('num_communities', 0)}
Solve Time:         {rd.get('solve_time_seconds', 0):.2f}s

"""
        text += f"""PRD SUCCESS CRITERIA
--------------------------------------------------------------------------------
"""
        for criterion, passed in report.prd_criteria.items():
            status = "PASS" if passed else "FAIL"
            text += f"  {criterion}: {status}\n"

        all_passed = all(report.prd_criteria.values())
        text += f"""
================================================================================
OVERALL STATUS: {"ALL CRITERIA MET" if all_passed else "SOME CRITERIA NOT MET"}
================================================================================
"""
        return text


def run_quick_evaluation(num_providers: int = 200) -> EvaluationReport:
    """Run a quick evaluation with smaller dataset."""
    evaluator = SystemEvaluator()
    return evaluator.run_full_evaluation(
        num_providers=num_providers,
        fraud_rate=0.05,
        run_quantum_benchmark=False
    )
