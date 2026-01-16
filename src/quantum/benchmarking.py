"""
PM-JAY Risk Profiling Engine - Quantum Benchmarking Framework

Benchmarks QUBO solvers against classical alternatives for
audit selection and ring discovery.

Reference: PRD Section 04.4 - Benchmarking Protocol
Success Criteria:
- Objective Gap vs Gurobi: < 5%
- Time-to-Solution: < 60 seconds
- Stability: < 2% std dev across 20 runs
"""

import time
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
import numpy as np
import pandas as pd
from loguru import logger

from .audit_selection import QUBOAuditSelector, AuditSelectionProblem, create_problem_from_scores
from .ring_discovery import QUBORingDiscovery, SuspiciousSubgraph
from ..config import qubo_audit_config, qubo_ring_config


@dataclass
class BenchmarkRun:
    """Single benchmark run result."""
    solver: str
    objective: float
    time_seconds: float
    is_feasible: bool
    num_selected: Optional[int] = None
    modularity: Optional[float] = None


@dataclass
class BenchmarkResult:
    """Complete benchmark result for a problem instance."""
    problem_type: str
    problem_size: int
    num_runs: int
    solvers: Dict[str, Dict[str, float]] = field(default_factory=dict)
    comparison: Dict[str, float] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)


class QuantumBenchmark:
    """
    Benchmark framework comparing quantum vs classical optimization.

    Implements the benchmarking protocol from PRD Section 04.4:
    1. Run each solver multiple times
    2. Compute mean, std of objective values
    3. Measure time-to-solution
    4. Calculate optimality gap vs classical optimal
    5. Report stability metrics

    Success Criteria (from PRD):
    - Audit Selection: < 5% gap vs Gurobi, < 60s, < 2% stability
    - Ring Discovery: Modularity >= Louvain, < 60s
    """

    def __init__(self):
        """Initialize benchmark framework."""
        self.audit_selector = QUBOAuditSelector(use_quantum=True)
        self.ring_discovery = QUBORingDiscovery(use_quantum=True)

    def benchmark_audit_selection(
        self,
        problem: AuditSelectionProblem,
        num_dwave_runs: int = 20,
        num_classical_runs: int = 5
    ) -> BenchmarkResult:
        """
        Benchmark audit selection solvers.

        Args:
            problem: AuditSelectionProblem instance
            num_dwave_runs: Number of D-Wave runs (for stability)
            num_classical_runs: Number of classical runs

        Returns:
            BenchmarkResult with comparisons
        """
        logger.info(f"Benchmarking audit selection: {problem.num_variables} hospitals")

        result = BenchmarkResult(
            problem_type="audit_selection",
            problem_size=problem.num_variables,
            num_runs=num_dwave_runs
        )

        # D-Wave Hybrid CQM
        logger.info("Running D-Wave CQM...")
        dwave_runs = self._run_solver_multiple(
            lambda: self.audit_selector.solve(problem, solver="DWAVE_CQM"),
            num_dwave_runs,
            get_objective=lambda r: r.objective_value,
            get_time=lambda r: r.solve_time_seconds,
            get_feasible=lambda r: r.is_feasible
        )
        result.solvers["dwave_cqm"] = self._compute_stats(dwave_runs)

        # OR-Tools (Classical)
        logger.info("Running OR-Tools...")
        ortools_runs = self._run_solver_multiple(
            lambda: self.audit_selector.solve(problem, solver="ORTOOLS"),
            num_classical_runs,
            get_objective=lambda r: r.objective_value,
            get_time=lambda r: r.solve_time_seconds,
            get_feasible=lambda r: r.is_feasible
        )
        result.solvers["ortools"] = self._compute_stats(ortools_runs)

        # Simulated Annealing (Classical baseline)
        logger.info("Running Simulated Annealing...")
        sa_runs = self._run_solver_multiple(
            lambda: self.audit_selector.solve(problem, solver="SA"),
            num_dwave_runs,
            get_objective=lambda r: r.objective_value,
            get_time=lambda r: r.solve_time_seconds,
            get_feasible=lambda r: r.is_feasible
        )
        result.solvers["simulated_annealing"] = self._compute_stats(sa_runs)

        # Compute comparisons
        result.comparison = self._compute_audit_comparisons(result.solvers)

        return result

    def benchmark_ring_discovery(
        self,
        subgraph: SuspiciousSubgraph,
        num_communities: int = 4,
        num_dwave_runs: int = 20,
        num_classical_runs: int = 5
    ) -> BenchmarkResult:
        """
        Benchmark ring discovery solvers.

        Args:
            subgraph: SuspiciousSubgraph to analyze
            num_communities: Number of communities
            num_dwave_runs: Number of D-Wave runs
            num_classical_runs: Number of classical runs

        Returns:
            BenchmarkResult with comparisons
        """
        logger.info(f"Benchmarking ring discovery: {subgraph.graph.number_of_nodes()} nodes")

        result = BenchmarkResult(
            problem_type="ring_discovery",
            problem_size=subgraph.graph.number_of_nodes(),
            num_runs=num_dwave_runs
        )

        # D-Wave Hybrid BQM
        if subgraph.graph.number_of_nodes() <= qubo_ring_config.max_nodes:
            logger.info("Running D-Wave BQM...")
            dwave_runs = self._run_solver_multiple(
                lambda: self.ring_discovery.solve(subgraph, num_communities, solver="DWAVE_BQM"),
                num_dwave_runs,
                get_objective=lambda r: r.modularity_score,
                get_time=lambda r: r.solve_time_seconds,
                get_feasible=lambda r: True
            )
            result.solvers["dwave_bqm"] = self._compute_stats(dwave_runs)

        # Louvain
        logger.info("Running Louvain...")
        louvain_runs = self._run_solver_multiple(
            lambda: self.ring_discovery.solve(subgraph, num_communities, solver="LOUVAIN"),
            num_classical_runs,
            get_objective=lambda r: r.modularity_score,
            get_time=lambda r: r.solve_time_seconds,
            get_feasible=lambda r: True
        )
        result.solvers["louvain"] = self._compute_stats(louvain_runs)

        # Simulated Annealing
        logger.info("Running Simulated Annealing...")
        sa_runs = self._run_solver_multiple(
            lambda: self.ring_discovery.solve(subgraph, num_communities, solver="SA"),
            num_dwave_runs,
            get_objective=lambda r: r.modularity_score,
            get_time=lambda r: r.solve_time_seconds,
            get_feasible=lambda r: True
        )
        result.solvers["simulated_annealing"] = self._compute_stats(sa_runs)

        # Compute comparisons
        result.comparison = self._compute_ring_comparisons(result.solvers)

        return result

    def _run_solver_multiple(
        self,
        solver_func,
        num_runs: int,
        get_objective,
        get_time,
        get_feasible
    ) -> List[BenchmarkRun]:
        """Run a solver multiple times and collect results."""
        runs = []

        for i in range(num_runs):
            try:
                start = time.time()
                result = solver_func()
                elapsed = time.time() - start

                runs.append(BenchmarkRun(
                    solver=result.solver_used if hasattr(result, 'solver_used') else "unknown",
                    objective=get_objective(result),
                    time_seconds=get_time(result) or elapsed,
                    is_feasible=get_feasible(result)
                ))
            except Exception as e:
                logger.warning(f"Run {i+1} failed: {e}")
                runs.append(BenchmarkRun(
                    solver="failed",
                    objective=0,
                    time_seconds=0,
                    is_feasible=False
                ))

        return runs

    def _compute_stats(self, runs: List[BenchmarkRun]) -> Dict[str, float]:
        """Compute statistics from benchmark runs."""
        feasible_runs = [r for r in runs if r.is_feasible]

        if not feasible_runs:
            return {
                "objective_mean": 0,
                "objective_std": 0,
                "objective_best": 0,
                "time_mean": 0,
                "time_std": 0,
                "feasibility_rate": 0,
                "num_runs": len(runs)
            }

        objectives = [r.objective for r in feasible_runs]
        times = [r.time_seconds for r in feasible_runs]

        return {
            "objective_mean": np.mean(objectives),
            "objective_std": np.std(objectives),
            "objective_best": np.max(objectives),
            "objective_worst": np.min(objectives),
            "time_mean": np.mean(times),
            "time_std": np.std(times),
            "feasibility_rate": len(feasible_runs) / len(runs),
            "num_runs": len(runs)
        }

    def _compute_audit_comparisons(self, solvers: Dict) -> Dict[str, float]:
        """Compute comparison metrics for audit selection."""
        dwave = solvers.get("dwave_cqm", {})
        ortools = solvers.get("ortools", {})

        dwave_obj = dwave.get("objective_mean", 0)
        ortools_obj = ortools.get("objective_best", 0)
        ortools_time = ortools.get("time_mean", 1)
        dwave_time = dwave.get("time_mean", 1)

        # Optimality gap
        if ortools_obj > 0:
            gap = (ortools_obj - dwave_obj) / ortools_obj * 100
        else:
            gap = 0

        # Stability (coefficient of variation)
        if dwave_obj > 0:
            stability = (dwave.get("objective_std", 0) / dwave_obj) * 100
        else:
            stability = 0

        # Speedup
        if dwave_time > 0:
            speedup = ortools_time / dwave_time
        else:
            speedup = 0

        return {
            "optimality_gap_pct": gap,
            "dwave_stability_pct": stability,
            "speedup_vs_ortools": speedup,
            "meets_gap_target": gap < qubo_audit_config.target_gap_vs_classical * 100,
            "meets_time_target": dwave.get("time_mean", 0) < qubo_audit_config.target_time_to_solution,
            "meets_stability_target": stability < qubo_audit_config.target_stability * 100
        }

    def _compute_ring_comparisons(self, solvers: Dict) -> Dict[str, float]:
        """Compute comparison metrics for ring discovery."""
        dwave = solvers.get("dwave_bqm", {})
        louvain = solvers.get("louvain", {})

        dwave_mod = dwave.get("objective_mean", 0) if dwave else 0
        louvain_mod = louvain.get("objective_mean", 0)

        # Modularity comparison
        if louvain_mod > 0:
            improvement = (dwave_mod - louvain_mod) / louvain_mod * 100
        else:
            improvement = 0

        return {
            "dwave_modularity": dwave_mod,
            "louvain_modularity": louvain_mod,
            "improvement_vs_louvain_pct": improvement,
            "meets_modularity_target": dwave_mod >= louvain_mod,
            "meets_time_target": dwave.get("time_mean", 0) < 60 if dwave else True
        }

    def generate_report(self, result: BenchmarkResult) -> str:
        """Generate human-readable benchmark report."""
        report = f"""
================================================================================
                    QUANTUM BENCHMARK REPORT
================================================================================

Problem Type:       {result.problem_type.upper()}
Problem Size:       {result.problem_size}
Timestamp:          {result.timestamp.isoformat()}
Runs per Solver:    {result.num_runs}

"""
        if result.problem_type == "audit_selection":
            report += self._format_audit_report(result)
        else:
            report += self._format_ring_report(result)

        return report

    def _format_audit_report(self, result: BenchmarkResult) -> str:
        """Format audit selection benchmark report."""
        comp = result.comparison

        report = """SOLVER RESULTS
--------------------------------------------------------------------------------
| Solver           | Objective (mean) | Objective (std) | Time (s) | Feasible |
|------------------|------------------|-----------------|----------|----------|
"""
        for solver_name, stats in result.solvers.items():
            report += f"| {solver_name:<16} | {stats.get('objective_mean', 0):>16,.0f} | "
            report += f"{stats.get('objective_std', 0):>15,.0f} | "
            report += f"{stats.get('time_mean', 0):>8.2f} | "
            report += f"{stats.get('feasibility_rate', 0)*100:>6.1f}% |\n"

        target_check = lambda x: "PASS" if x else "FAIL"

        report += f"""
PRD SUCCESS CRITERIA
--------------------------------------------------------------------------------
| Criterion                | Value    | Target   | Status |
|--------------------------|----------|----------|--------|
| Optimality Gap vs OR-Tools | {comp.get('optimality_gap_pct', 0):>6.2f}% | < 5.0%   | {target_check(comp.get('meets_gap_target', False))}   |
| Time-to-Solution         | {result.solvers.get('dwave_cqm', {}).get('time_mean', 0):>6.1f}s | < 60s    | {target_check(comp.get('meets_time_target', False))}   |
| Stability (CV)           | {comp.get('dwave_stability_pct', 0):>6.2f}% | < 2.0%   | {target_check(comp.get('meets_stability_target', False))}   |
| Speedup vs Classical     | {comp.get('speedup_vs_ortools', 0):>6.2f}x |          |        |

================================================================================
"""
        return report

    def _format_ring_report(self, result: BenchmarkResult) -> str:
        """Format ring discovery benchmark report."""
        comp = result.comparison

        report = """SOLVER RESULTS
--------------------------------------------------------------------------------
| Solver           | Modularity (mean) | Modularity (std) | Time (s) |
|------------------|-------------------|------------------|----------|
"""
        for solver_name, stats in result.solvers.items():
            report += f"| {solver_name:<16} | {stats.get('objective_mean', 0):>17.4f} | "
            report += f"{stats.get('objective_std', 0):>16.4f} | "
            report += f"{stats.get('time_mean', 0):>8.2f} |\n"

        target_check = lambda x: "PASS" if x else "FAIL"

        report += f"""
PRD SUCCESS CRITERIA
--------------------------------------------------------------------------------
| Criterion                | Value    | Target        | Status |
|--------------------------|----------|---------------|--------|
| Modularity vs Louvain    | {comp.get('dwave_modularity', 0):>6.4f} | >= {comp.get('louvain_modularity', 0):.4f}    | {target_check(comp.get('meets_modularity_target', False))}   |
| Time-to-Solution         | {result.solvers.get('dwave_bqm', {}).get('time_mean', 0):>6.1f}s | < 60s         | {target_check(comp.get('meets_time_target', False))}   |
| Improvement vs Louvain   | {comp.get('improvement_vs_louvain_pct', 0):>6.2f}% |               |        |

================================================================================
"""
        return report


def run_full_benchmark(
    provider_scores_df: pd.DataFrame,
    claims_df: pd.DataFrame,
    trigger_provider: str = None,
    budget: float = 5000000,
    capacity: int = 50
) -> Tuple[BenchmarkResult, BenchmarkResult]:
    """
    Run complete benchmark suite for both audit selection and ring discovery.

    Args:
        provider_scores_df: Provider risk scores
        claims_df: Claims data for graph construction
        trigger_provider: Provider to trigger ring discovery
        budget: Audit budget
        capacity: Investigator capacity

    Returns:
        Tuple of (audit_result, ring_result)
    """
    benchmark = QuantumBenchmark()

    # Audit Selection Benchmark
    logger.info("=" * 60)
    logger.info("AUDIT SELECTION BENCHMARK")
    logger.info("=" * 60)

    problem = create_problem_from_scores(provider_scores_df, budget, capacity)
    audit_result = benchmark.benchmark_audit_selection(problem, num_dwave_runs=5, num_classical_runs=3)
    print(benchmark.generate_report(audit_result))

    # Ring Discovery Benchmark
    logger.info("=" * 60)
    logger.info("RING DISCOVERY BENCHMARK")
    logger.info("=" * 60)

    if trigger_provider is None:
        trigger_provider = provider_scores_df.nlargest(1, 'risk_score_composite')['provider_id'].iloc[0]

    ring_discoverer = QUBORingDiscovery(use_quantum=True)
    subgraph = ring_discoverer.build_suspicious_subgraph(
        trigger_provider, claims_df, depth=2
    )
    ring_result = benchmark.benchmark_ring_discovery(subgraph, num_dwave_runs=5, num_classical_runs=3)
    print(benchmark.generate_report(ring_result))

    return audit_result, ring_result
