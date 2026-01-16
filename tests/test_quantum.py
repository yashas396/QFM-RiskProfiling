"""
PM-JAY Risk Profiling Engine - Quantum Module Tests

Tests for QUBO audit selection and ring discovery.
"""

import pytest
import numpy as np
import pandas as pd
import networkx as nx

from src.data.synthetic_data import SyntheticDataGenerator
from src.models.provider_risk import ProviderRiskScorer
from src.quantum.audit_selection import (
    QUBOAuditSelector,
    AuditSelectionProblem,
    create_problem_from_scores
)
from src.quantum.ring_discovery import QUBORingDiscovery, SuspiciousSubgraph
from src.quantum.benchmarking import QuantumBenchmark


@pytest.fixture
def sample_dataset():
    """Generate sample dataset for testing."""
    generator = SyntheticDataGenerator(seed=42)
    return generator.generate_complete_dataset(num_providers=100, fraud_rate=0.05)


@pytest.fixture
def provider_scores(sample_dataset):
    """Generate provider scores."""
    claims_df = sample_dataset["claims"]
    providers_df = sample_dataset["providers"]

    scorer = ProviderRiskScorer()
    return scorer.score_all_providers(claims_df, providers_df)


class TestAuditSelectionProblem:
    """Tests for audit selection problem formulation."""

    def test_create_problem_from_scores(self, provider_scores):
        """Test problem creation from scores."""
        problem = create_problem_from_scores(
            provider_scores,
            budget=1000000,
            capacity=20
        )

        assert problem.num_variables == len(provider_scores)
        assert problem.budget == 1000000
        assert problem.capacity == 20
        assert len(problem.expected_recovery) == problem.num_variables
        assert len(problem.costs) == problem.num_variables

    def test_problem_constraints(self, provider_scores):
        """Test that problem constraints are properly set."""
        problem = create_problem_from_scores(
            provider_scores,
            budget=500000,
            capacity=10
        )

        # All costs should be positive
        assert all(c > 0 for c in problem.costs)
        # Expected recovery should be non-negative
        assert all(r >= 0 for r in problem.expected_recovery)


class TestQUBOAuditSelector:
    """Tests for QUBO audit selection solver."""

    def test_selector_initialization(self):
        """Test selector can be initialized."""
        selector = QUBOAuditSelector(use_quantum=False)
        assert selector is not None

    def test_solve_with_sa(self, provider_scores):
        """Test solving with simulated annealing."""
        problem = create_problem_from_scores(
            provider_scores,
            budget=1000000,
            capacity=20
        )

        selector = QUBOAuditSelector(use_quantum=False)
        result = selector.solve(problem, solver="SA")

        assert result is not None
        assert result.is_feasible or result.num_selected == 0
        assert result.objective_value >= 0
        assert result.num_selected <= problem.capacity

    def test_solve_with_ortools(self, provider_scores):
        """Test solving with OR-Tools."""
        problem = create_problem_from_scores(
            provider_scores,
            budget=1000000,
            capacity=20
        )

        selector = QUBOAuditSelector(use_quantum=False)
        result = selector.solve(problem, solver="ORTOOLS")

        assert result is not None
        assert result.is_feasible
        assert result.objective_value >= 0
        # Budget constraint should be satisfied
        assert result.total_cost <= problem.budget

    def test_budget_constraint(self, provider_scores):
        """Test that budget constraint is respected."""
        problem = create_problem_from_scores(
            provider_scores,
            budget=100000,  # Very small budget
            capacity=50
        )

        selector = QUBOAuditSelector(use_quantum=False)
        result = selector.solve(problem, solver="ORTOOLS")

        if result.is_feasible:
            assert result.total_cost <= problem.budget

    def test_capacity_constraint(self, provider_scores):
        """Test that capacity constraint is respected."""
        problem = create_problem_from_scores(
            provider_scores,
            budget=10000000,  # Large budget
            capacity=5  # Very small capacity
        )

        selector = QUBOAuditSelector(use_quantum=False)
        result = selector.solve(problem, solver="ORTOOLS")

        assert result.num_selected <= problem.capacity


class TestQUBORingDiscovery:
    """Tests for QUBO ring discovery solver."""

    def test_ring_discovery_initialization(self):
        """Test ring discoverer can be initialized."""
        discoverer = QUBORingDiscovery(use_quantum=False)
        assert discoverer is not None

    def test_build_subgraph(self, sample_dataset):
        """Test subgraph construction."""
        claims_df = sample_dataset["claims"]
        trigger_provider = claims_df["provider_id"].iloc[0]

        discoverer = QUBORingDiscovery(use_quantum=False)
        subgraph = discoverer.build_suspicious_subgraph(
            trigger_provider, claims_df, depth=2
        )

        assert subgraph is not None
        assert subgraph.graph is not None
        assert trigger_provider in subgraph.graph.nodes()

    def test_solve_with_louvain(self, sample_dataset):
        """Test solving with Louvain algorithm."""
        claims_df = sample_dataset["claims"]
        trigger_provider = claims_df["provider_id"].iloc[0]

        discoverer = QUBORingDiscovery(use_quantum=False)
        subgraph = discoverer.build_suspicious_subgraph(
            trigger_provider, claims_df, depth=2
        )

        if subgraph.graph.number_of_nodes() >= 3:
            result = discoverer.solve(subgraph, num_communities=4, solver="LOUVAIN")

            assert result is not None
            assert result.modularity_score >= -0.5  # Modularity can be negative
            assert len(result.communities) > 0

    def test_solve_with_sa(self, sample_dataset):
        """Test solving with simulated annealing."""
        claims_df = sample_dataset["claims"]
        trigger_provider = claims_df["provider_id"].iloc[0]

        discoverer = QUBORingDiscovery(use_quantum=False)
        subgraph = discoverer.build_suspicious_subgraph(
            trigger_provider, claims_df, depth=1  # Smaller depth for faster test
        )

        if subgraph.graph.number_of_nodes() >= 3:
            result = discoverer.solve(subgraph, num_communities=3, solver="SA")

            assert result is not None
            assert len(result.communities) > 0

    def test_small_graph_handling(self):
        """Test handling of very small graphs."""
        G = nx.Graph()
        G.add_edge("A", "B", weight=1)

        discoverer = QUBORingDiscovery(use_quantum=False)
        subgraph = SuspiciousSubgraph(
            graph=G,
            trigger_node="A",
            node_mapping={"A": 0, "B": 1}
        )

        # Should handle gracefully
        result = discoverer.solve(subgraph, num_communities=2, solver="LOUVAIN")
        assert result is not None


class TestQuantumBenchmark:
    """Tests for quantum benchmarking framework."""

    def test_benchmark_initialization(self):
        """Test benchmark can be initialized."""
        benchmark = QuantumBenchmark()
        assert benchmark is not None

    def test_benchmark_audit_selection(self, provider_scores):
        """Test audit selection benchmarking."""
        problem = create_problem_from_scores(
            provider_scores,
            budget=1000000,
            capacity=20
        )

        benchmark = QuantumBenchmark()
        # Use very few runs for testing
        result = benchmark.benchmark_audit_selection(
            problem,
            num_dwave_runs=2,
            num_classical_runs=2
        )

        assert result is not None
        assert result.problem_type == "audit_selection"
        assert "ortools" in result.solvers or "simulated_annealing" in result.solvers

    def test_generate_report(self, provider_scores):
        """Test report generation."""
        problem = create_problem_from_scores(
            provider_scores,
            budget=1000000,
            capacity=20
        )

        benchmark = QuantumBenchmark()
        result = benchmark.benchmark_audit_selection(
            problem,
            num_dwave_runs=2,
            num_classical_runs=2
        )

        report = benchmark.generate_report(result)
        assert isinstance(report, str)
        assert "BENCHMARK REPORT" in report


class TestCQMFormulation:
    """Tests for CQM/BQM formulation correctness."""

    def test_cqm_build(self, provider_scores):
        """Test CQM construction."""
        problem = create_problem_from_scores(
            provider_scores,
            budget=1000000,
            capacity=20
        )

        selector = QUBOAuditSelector(use_quantum=False)
        cqm = selector.build_cqm(problem)

        assert cqm is not None
        # Should have budget and capacity constraints
        assert len(cqm.constraints) >= 2

    def test_bqm_build_modularity(self, sample_dataset):
        """Test BQM construction for modularity."""
        claims_df = sample_dataset["claims"]
        trigger_provider = claims_df["provider_id"].iloc[0]

        discoverer = QUBORingDiscovery(use_quantum=False)
        subgraph = discoverer.build_suspicious_subgraph(
            trigger_provider, claims_df, depth=1
        )

        if subgraph.graph.number_of_nodes() >= 3:
            bqm = discoverer.build_modularity_bqm(subgraph.graph, num_communities=3)
            assert bqm is not None
            # BQM should have variables for each node x community
            assert bqm.num_variables > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
