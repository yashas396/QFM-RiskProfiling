#!/usr/bin/env python3
"""
PM-JAY Risk Profiling Engine - Demo Script

This script demonstrates the complete MVP functionality:
1. Synthetic Data Generation
2. Feature Engineering & Fraud Model Training
3. Provider Risk Scoring
4. QUBO Audit Selection (Quantum/Classical)
5. QUBO Ring Discovery (Quantum/Classical)
6. Full Evaluation Report

Usage:
    python run_demo.py
    python run_demo.py --providers 500 --fraud-rate 0.05
    python run_demo.py --quantum  # Enable D-Wave (requires API token)
"""

import argparse
import sys
import time
from datetime import datetime

# Add src to path
sys.path.insert(0, ".")

from loguru import logger


def setup_logging():
    """Configure logging."""
    logger.remove()
    logger.add(
        sys.stderr,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>",
        level="INFO"
    )


def print_banner():
    """Print startup banner."""
    print("""
================================================================================
     PM-JAY CLAIMS RISK PROFILING & SMART AUDIT TARGETING ENGINE
                    Hybrid Quantum-Classical MVP Demo
================================================================================
    Organization: Quantum Gandiva AI (QGAI)
    Division: Quantum Financial Modelling
    Version: 1.0.0
================================================================================
    """)


def run_demo(num_providers: int = 200, fraud_rate: float = 0.05, use_quantum: bool = False):
    """
    Run the complete MVP demonstration.

    Args:
        num_providers: Number of providers to generate
        fraud_rate: Fraud rate for synthetic data
        use_quantum: Whether to use D-Wave quantum solver
    """
    start_time = time.time()

    # ==========================================================================
    # STEP 1: Generate Synthetic Data
    # ==========================================================================
    print("\n" + "=" * 60)
    print("STEP 1: GENERATING SYNTHETIC PM-JAY DATA")
    print("=" * 60)

    from src.data.synthetic_data import SyntheticDataGenerator

    generator = SyntheticDataGenerator(seed=42)
    dataset = generator.generate_complete_dataset(
        num_providers=num_providers,
        fraud_rate=fraud_rate
    )

    print(f"  Providers Generated:   {len(dataset['providers'])}")
    print(f"  Beneficiaries:         {len(dataset['beneficiaries'])}")
    print(f"  Claims Generated:      {len(dataset['claims'])}")
    print(f"  Fraud Rate:            {fraud_rate * 100:.1f}%")
    print(f"  Actual Frauds:         {dataset['claims']['is_fraud'].sum()}")

    claims_df = dataset["claims"]
    providers_df = dataset["providers"]

    # ==========================================================================
    # STEP 2: Feature Engineering
    # ==========================================================================
    print("\n" + "=" * 60)
    print("STEP 2: COMPUTING FEATURES")
    print("=" * 60)

    from src.models.feature_engineering import FeatureEngineeringPipeline

    pipeline = FeatureEngineeringPipeline()
    features_df = pipeline.compute_all_features(claims_df, providers_df)

    print(f"  Features Computed:     {features_df.shape[1]}")
    print(f"  Sample Features:       {list(features_df.columns[:5])}")

    # ==========================================================================
    # STEP 3: Train Fraud Detection Model
    # ==========================================================================
    print("\n" + "=" * 60)
    print("STEP 3: TRAINING FRAUD DETECTION MODEL")
    print("=" * 60)

    from sklearn.model_selection import train_test_split
    from src.models.fraud_model import ClaimFraudModel
    from src.evaluation.metrics import compute_classification_metrics

    y = claims_df["is_fraud"].values
    X = features_df.values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = ClaimFraudModel()
    model.train(X_train, y_train, X_test, y_test)

    # Evaluate
    y_proba = model.predict_proba(X_test)
    metrics = compute_classification_metrics(y_test, y_proba)

    print(f"  Algorithm:             XGBoost")
    print(f"  Training Samples:      {len(X_train)}")
    print(f"  Test Samples:          {len(X_test)}")
    print(f"  ROC-AUC:               {metrics.roc_auc:.4f}")
    print(f"  PR-AUC:                {metrics.pr_auc:.4f} (target >= 0.35)")
    print(f"  Brier Score:           {metrics.brier_score:.4f} (target <= 0.15)")

    # ==========================================================================
    # STEP 4: Provider Risk Scoring
    # ==========================================================================
    print("\n" + "=" * 60)
    print("STEP 4: SCORING PROVIDER RISK")
    print("=" * 60)

    from src.models.provider_risk import ProviderRiskScorer

    scorer = ProviderRiskScorer()
    scores_df = scorer.score_all_providers(claims_df, providers_df)

    # Show distribution
    critical = len(scores_df[scores_df["risk_tier"] == "critical"])
    high = len(scores_df[scores_df["risk_tier"] == "high"])
    medium = len(scores_df[scores_df["risk_tier"] == "medium"])
    low = len(scores_df[scores_df["risk_tier"] == "low"])

    print(f"  Total Providers Scored: {len(scores_df)}")
    print(f"  Risk Distribution:")
    print(f"    Critical:            {critical}")
    print(f"    High:                {high}")
    print(f"    Medium:              {medium}")
    print(f"    Low:                 {low}")

    # Show top 5 risky providers
    print("\n  Top 5 High-Risk Providers:")
    top5 = scores_df.nlargest(5, "risk_score_composite")[
        ["provider_id", "risk_score_composite", "risk_tier"]
    ]
    for _, row in top5.iterrows():
        print(f"    {row['provider_id']}: {row['risk_score_composite']:.4f} ({row['risk_tier']})")

    # ==========================================================================
    # STEP 5: QUBO Audit Selection
    # ==========================================================================
    print("\n" + "=" * 60)
    print("STEP 5: QUBO AUDIT SELECTION OPTIMIZATION")
    print("=" * 60)

    from src.quantum.audit_selection import QUBOAuditSelector, create_problem_from_scores

    # Create optimization problem
    problem = create_problem_from_scores(
        scores_df,
        budget=2000000,  # 20 lakh budget
        capacity=30      # Max 30 investigations
    )

    print(f"  Budget:                INR {problem.budget:,.0f}")
    print(f"  Capacity:              {problem.capacity} investigations")
    print(f"  Variables:             {problem.num_variables} hospitals")

    # Solve
    selector = QUBOAuditSelector(use_quantum=use_quantum)

    if use_quantum:
        print(f"  Solver:                D-Wave Hybrid CQM")
        result = selector.solve(problem, solver="DWAVE_CQM")
    else:
        print(f"  Solver:                OR-Tools (Classical)")
        result = selector.solve(problem, solver="ORTOOLS")

    print(f"\n  OPTIMIZATION RESULTS:")
    print(f"    Solver Used:         {result.solver_used}")
    print(f"    Solve Time:          {result.solve_time_seconds:.2f} seconds")
    print(f"    Is Feasible:         {result.is_feasible}")
    print(f"    Hospitals Selected:  {result.num_selected}")
    print(f"    Total Cost:          INR {result.total_cost:,.0f}")
    print(f"    Budget Utilization:  {result.budget_utilization * 100:.1f}%")
    print(f"    Expected Recovery:   INR {result.objective_value:,.0f}")

    # ==========================================================================
    # STEP 6: QUBO Ring Discovery
    # ==========================================================================
    print("\n" + "=" * 60)
    print("STEP 6: QUBO RING/COLLUSION DETECTION")
    print("=" * 60)

    from src.quantum.ring_discovery import QUBORingDiscovery

    # Use top risk provider as trigger
    trigger_provider = scores_df.nlargest(1, "risk_score_composite")["provider_id"].iloc[0]
    print(f"  Trigger Provider:      {trigger_provider}")

    ring_discoverer = QUBORingDiscovery(use_quantum=use_quantum)
    subgraph = ring_discoverer.build_suspicious_subgraph(
        trigger_provider, claims_df, depth=2
    )

    print(f"  Subgraph Nodes:        {subgraph.graph.number_of_nodes()}")
    print(f"  Subgraph Edges:        {subgraph.graph.number_of_edges()}")

    if subgraph.graph.number_of_nodes() >= 3:
        if use_quantum:
            print(f"  Solver:                D-Wave Hybrid BQM")
            ring_result = ring_discoverer.solve(subgraph, num_communities=4, solver="DWAVE_BQM")
        else:
            print(f"  Solver:                Louvain (Classical)")
            ring_result = ring_discoverer.solve(subgraph, num_communities=4, solver="LOUVAIN")

        print(f"\n  RING DETECTION RESULTS:")
        print(f"    Solver Used:         {ring_result.solver_used}")
        print(f"    Solve Time:          {ring_result.solve_time_seconds:.2f} seconds")
        print(f"    Modularity Score:    {ring_result.modularity_score:.4f}")
        print(f"    Communities Found:   {len(ring_result.communities)}")

        if ring_result.ring_nodes:
            print(f"    Trigger's Ring Size: {len(ring_result.ring_nodes)} entities")
            print(f"    Ring Members:        {list(ring_result.ring_nodes)[:5]}...")
    else:
        print("  Subgraph too small for ring detection")

    # ==========================================================================
    # STEP 7: Full System Evaluation
    # ==========================================================================
    print("\n" + "=" * 60)
    print("STEP 7: SYSTEM EVALUATION")
    print("=" * 60)

    from src.evaluation.evaluator import SystemEvaluator

    evaluator = SystemEvaluator()

    # Check PRD criteria
    prd_results = {
        "PR-AUC >= 0.35": metrics.pr_auc >= 0.35,
        "Brier Score <= 0.15": metrics.brier_score <= 0.15,
        "Audit Time < 60s": result.solve_time_seconds < 60,
        "Solution Feasible": result.is_feasible
    }

    print("\n  PRD SUCCESS CRITERIA:")
    all_pass = True
    for criterion, passed in prd_results.items():
        status = "PASS" if passed else "FAIL"
        print(f"    {criterion}: {status}")
        if not passed:
            all_pass = False

    # ==========================================================================
    # SUMMARY
    # ==========================================================================
    total_time = time.time() - start_time

    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
    print(f"  Total Execution Time:  {total_time:.2f} seconds")
    print(f"  Overall Status:        {'ALL CRITERIA MET' if all_pass else 'SOME CRITERIA NOT MET'}")

    if use_quantum:
        print("\n  NOTE: D-Wave quantum solver was used for optimization.")
    else:
        print("\n  NOTE: Classical solvers were used. Set --quantum flag for D-Wave.")

    print("""
================================================================================
                          END OF DEMO
================================================================================

To start the API server:
    uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

API Documentation:
    http://localhost:8000/docs

Run tests:
    pytest tests/ -v
    """)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="PM-JAY Risk Profiling Engine Demo"
    )
    parser.add_argument(
        "--providers", type=int, default=200,
        help="Number of providers to generate (default: 200)"
    )
    parser.add_argument(
        "--fraud-rate", type=float, default=0.05,
        help="Fraud rate for synthetic data (default: 0.05)"
    )
    parser.add_argument(
        "--quantum", action="store_true",
        help="Use D-Wave quantum solver (requires DWAVE_API_TOKEN)"
    )

    args = parser.parse_args()

    setup_logging()
    print_banner()

    try:
        run_demo(
            num_providers=args.providers,
            fraud_rate=args.fraud_rate,
            use_quantum=args.quantum
        )
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Demo failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
