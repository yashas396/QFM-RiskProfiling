"""
PM-JAY Risk Profiling Engine - QUBO Audit Selection

Constrained Quadratic Model (CQM) for optimal audit target selection.

This module solves the constrained knapsack optimization problem:
- MAXIMIZE: Expected fraud recovery
- SUBJECT TO: Budget, geographic coverage, investigator capacity constraints

Reference: PRD Section 04.2 - QUBO Audit Selection
Mathematical Formulation: PRD Section 02.6 - Problem 1
"""

import time
from typing import Dict, List, Optional, Tuple, Any
from datetime import date
from dataclasses import dataclass
import numpy as np
from loguru import logger

# D-Wave imports
try:
    import dimod
    from dimod import ConstrainedQuadraticModel, Binary, BinaryQuadraticModel
    from dwave.system import LeapHybridCQMSampler, LeapHybridBQMSampler
    from dwave.samplers import SimulatedAnnealingSampler
    DWAVE_AVAILABLE = True
except ImportError:
    DWAVE_AVAILABLE = False
    logger.warning("D-Wave Ocean SDK not available. Using classical fallbacks only.")

# Classical fallback
try:
    from ortools.linear_solver import pywraplp
    ORTOOLS_AVAILABLE = True
except ImportError:
    ORTOOLS_AVAILABLE = False
    logger.warning("OR-Tools not available. Some fallbacks disabled.")

from ..config import qubo_audit_config
from ..data.schemas import AuditSelectionResult


@dataclass
class AuditSelectionProblem:
    """
    Container for audit selection problem instance.

    Attributes:
        hospitals: List of hospital IDs
        risk_scores: Expected fraud recovery per hospital {hospital_id: amount}
        audit_costs: Cost to audit each hospital {hospital_id: cost}
        budget: Total budget constraint
        regions: Region assignment {region_id: [hospital_ids]}
        min_coverage: Minimum audits per region {region_id: count}
        max_coverage: Maximum audits per region {region_id: count}
        capacity: Total investigator capacity
    """
    hospitals: List[str]
    risk_scores: Dict[str, float]
    audit_costs: Dict[str, float]
    budget: float
    regions: Dict[str, List[str]]
    min_coverage: Dict[str, int]
    max_coverage: Dict[str, int]
    capacity: int

    @property
    def num_variables(self) -> int:
        return len(self.hospitals)

    @property
    def num_constraints(self) -> int:
        return 1 + len(self.regions) * 2 + 1  # budget + coverage + capacity


class QUBOAuditSelector:
    """
    QUBO-based audit selection optimizer using D-Wave hybrid solvers.

    Solves the constrained knapsack problem:
        MAXIMIZE:   Σᵢ rᵢ × xᵢ                    (Expected fraud recovery)
        SUBJECT TO:
            Σᵢ cᵢ × xᵢ ≤ B                        (Budget constraint)
            Σᵢ∈Rⱼ xᵢ ≥ Lⱼ  ∀j                    (Geographic min coverage)
            Σᵢ∈Rⱼ xᵢ ≤ Uⱼ  ∀j                    (Geographic max coverage)
            Σᵢ xᵢ ≤ K                             (Investigator capacity)
            xᵢ ∈ {0, 1}                           (Binary decision)

    Reference: PRD Section 04.2
    Success Criteria:
    - Optimality gap vs Gurobi: < 5%
    - Time-to-solution: < 60 seconds
    - Stability: < 2% std dev across 20 runs
    """

    def __init__(self, use_quantum: bool = True, time_limit: int = None):
        """
        Initialize the QUBO audit selector.

        Args:
            use_quantum: Whether to use D-Wave (True) or classical only (False)
            time_limit: Solver time limit in seconds (default from config)
        """
        self.use_quantum = use_quantum and DWAVE_AVAILABLE
        self.time_limit = time_limit or qubo_audit_config.time_limit
        self._last_solve_time: float = 0
        self._last_solver_used: str = ""

        if self.use_quantum:
            logger.info("QUBOAuditSelector initialized with D-Wave quantum solver")
        else:
            logger.info("QUBOAuditSelector initialized with classical solver only")

    def build_cqm(self, problem: AuditSelectionProblem) -> "ConstrainedQuadraticModel":
        """
        Build Constrained Quadratic Model for audit selection.

        Args:
            problem: AuditSelectionProblem instance

        Returns:
            CQM ready for D-Wave LeapHybridCQMSampler

        Reference: PRD Section 04.2.6
        """
        if not DWAVE_AVAILABLE:
            raise RuntimeError("D-Wave SDK not available")

        logger.info(f"Building CQM with {problem.num_variables} hospitals...")

        cqm = ConstrainedQuadraticModel()

        # Create binary decision variables
        x = {h: Binary(f"x_{h}") for h in problem.hospitals}

        # OBJECTIVE: Maximize expected fraud recovery
        # Note: CQM minimizes, so we negate the objective
        objective = -sum(
            problem.risk_scores.get(h, 0) * x[h]
            for h in problem.hospitals
        )
        cqm.set_objective(objective)

        # C1: Budget constraint
        # Σᵢ cᵢ × xᵢ ≤ B
        budget_expr = sum(
            problem.audit_costs.get(h, 0) * x[h]
            for h in problem.hospitals
        )
        cqm.add_constraint(budget_expr <= problem.budget, label="budget")
        logger.debug(f"Added budget constraint: <= {problem.budget}")

        # C2 & C3: Geographic coverage constraints
        for region_id, hospital_list in problem.regions.items():
            region_sum = sum(x[h] for h in hospital_list if h in x)

            # Lower bound: Σᵢ∈Rⱼ xᵢ ≥ Lⱼ
            min_cov = problem.min_coverage.get(region_id, 0)
            if min_cov > 0:
                cqm.add_constraint(
                    region_sum >= min_cov,
                    label=f"min_coverage_{region_id}"
                )

            # Upper bound: Σᵢ∈Rⱼ xᵢ ≤ Uⱼ
            max_cov = problem.max_coverage.get(region_id, float('inf'))
            if max_cov < float('inf'):
                cqm.add_constraint(
                    region_sum <= max_cov,
                    label=f"max_coverage_{region_id}"
                )

        logger.debug(f"Added coverage constraints for {len(problem.regions)} regions")

        # C4: Investigator capacity constraint
        # Σᵢ xᵢ ≤ K
        total_selected = sum(x[h] for h in problem.hospitals)
        cqm.add_constraint(total_selected <= problem.capacity, label="capacity")
        logger.debug(f"Added capacity constraint: <= {problem.capacity}")

        logger.info(f"CQM built with {len(cqm.variables)} variables, {len(cqm.constraints)} constraints")
        return cqm

    def solve(
        self,
        problem: AuditSelectionProblem,
        solver: str = "AUTO"
    ) -> AuditSelectionResult:
        """
        Solve the audit selection problem.

        Args:
            problem: AuditSelectionProblem instance
            solver: Solver to use ("DWAVE_CQM", "ORTOOLS", "SA", "AUTO")

        Returns:
            AuditSelectionResult with selected hospitals and metrics
        """
        logger.info(f"Solving audit selection: {problem.num_variables} hospitals, solver={solver}")

        start_time = time.time()

        # Auto-select solver
        if solver == "AUTO":
            if self.use_quantum:
                solver = "DWAVE_CQM"
            elif ORTOOLS_AVAILABLE:
                solver = "ORTOOLS"
            else:
                solver = "SA"

        # Solve with selected method
        try:
            if solver == "DWAVE_CQM" and DWAVE_AVAILABLE:
                result = self._solve_dwave_cqm(problem)
            elif solver == "ORTOOLS" and ORTOOLS_AVAILABLE:
                result = self._solve_ortools(problem)
            else:
                result = self._solve_simulated_annealing(problem)
        except Exception as e:
            logger.error(f"Solver {solver} failed: {e}. Falling back to SA.")
            result = self._solve_simulated_annealing(problem)

        solve_time = time.time() - start_time
        self._last_solve_time = solve_time
        self._last_solver_used = result.solver_used

        logger.info(f"Solved in {solve_time:.2f}s with {result.solver_used}")
        logger.info(f"Selected {result.num_selected} hospitals, objective={result.objective_value:.2f}")

        return result

    def _solve_dwave_cqm(self, problem: AuditSelectionProblem) -> AuditSelectionResult:
        """Solve using D-Wave LeapHybridCQMSampler."""
        cqm = self.build_cqm(problem)

        sampler = LeapHybridCQMSampler()
        sampleset = sampler.sample_cqm(cqm, time_limit=self.time_limit)

        # Get best feasible solution
        feasible = sampleset.filter(lambda s: s.is_feasible)

        if len(feasible) > 0:
            best = feasible.first
            selected = [
                var.split("_", 1)[1]
                for var, val in best.sample.items()
                if val == 1
            ]
            objective = -best.energy  # Negate back
            is_feasible = True
        else:
            # Fallback: get best infeasible
            best = sampleset.first
            selected = [
                var.split("_", 1)[1]
                for var, val in best.sample.items()
                if val == 1
            ]
            objective = -best.energy
            is_feasible = False
            logger.warning("No feasible solution found, returning best infeasible")

        return self._build_result(problem, selected, objective, "DWAVE_CQM", is_feasible)

    def _solve_ortools(self, problem: AuditSelectionProblem) -> AuditSelectionResult:
        """Solve using OR-Tools MILP solver (classical fallback)."""
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            raise RuntimeError("OR-Tools SCIP solver not available")

        # Create binary variables
        x = {h: solver.IntVar(0, 1, f"x_{h}") for h in problem.hospitals}

        # Objective: maximize expected recovery
        solver.Maximize(
            sum(problem.risk_scores.get(h, 0) * x[h] for h in problem.hospitals)
        )

        # Budget constraint
        solver.Add(
            sum(problem.audit_costs.get(h, 0) * x[h] for h in problem.hospitals) <= problem.budget
        )

        # Coverage constraints
        for region_id, hospital_list in problem.regions.items():
            region_sum = sum(x[h] for h in hospital_list if h in x)

            min_cov = problem.min_coverage.get(region_id, 0)
            if min_cov > 0:
                solver.Add(region_sum >= min_cov)

            max_cov = problem.max_coverage.get(region_id, float('inf'))
            if max_cov < float('inf'):
                solver.Add(region_sum <= max_cov)

        # Capacity constraint
        solver.Add(sum(x[h] for h in problem.hospitals) <= problem.capacity)

        # Solve
        solver.SetTimeLimit(self.time_limit * 1000)  # milliseconds
        status = solver.Solve()

        if status in [pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE]:
            selected = [h for h in problem.hospitals if x[h].solution_value() > 0.5]
            objective = solver.Objective().Value()
            is_feasible = True
        else:
            selected = []
            objective = 0
            is_feasible = False

        return self._build_result(problem, selected, objective, "ORTOOLS", is_feasible)

    def _solve_simulated_annealing(self, problem: AuditSelectionProblem) -> AuditSelectionResult:
        """Solve using simulated annealing (classical fallback)."""
        # Build QUBO with penalty functions
        bqm = self._build_penalty_bqm(problem)

        sampler = SimulatedAnnealingSampler()
        sampleset = sampler.sample(bqm, num_reads=1000, num_sweeps=1000)

        best = sampleset.first
        selected = [
            var.split("_", 1)[1]
            for var, val in best.sample.items()
            if var.startswith("x_") and val == 1
        ]

        # Verify feasibility
        is_feasible = self._check_feasibility(problem, selected)
        objective = sum(problem.risk_scores.get(h, 0) for h in selected)

        return self._build_result(problem, selected, objective, "SA", is_feasible)

    def _build_penalty_bqm(self, problem: AuditSelectionProblem) -> "BinaryQuadraticModel":
        """
        Build QUBO with penalty functions for unconstrained solver.

        Reference: PRD Section 04.2.7
        """
        linear = {}
        quadratic = {}

        # Determine penalty strength
        max_reward = max(problem.risk_scores.values()) if problem.risk_scores else 1
        penalty = qubo_audit_config.budget_penalty_multiplier * max_reward

        # Objective terms (negative because we minimize)
        for h in problem.hospitals:
            linear[f"x_{h}"] = -problem.risk_scores.get(h, 0)

        # Budget penalty: λ₁ × (Σᵢ cᵢ × xᵢ - B)²
        # Simplified: penalize if over budget
        for i, h1 in enumerate(problem.hospitals):
            for h2 in problem.hospitals[i:]:
                cost_product = problem.audit_costs.get(h1, 0) * problem.audit_costs.get(h2, 0)
                if cost_product > 0:
                    key = (f"x_{h1}", f"x_{h2}") if h1 <= h2 else (f"x_{h2}", f"x_{h1}")
                    quadratic[key] = quadratic.get(key, 0) + penalty * cost_product / (problem.budget ** 2)

        bqm = BinaryQuadraticModel(linear, quadratic, 0.0, dimod.BINARY)
        return bqm

    def _check_feasibility(self, problem: AuditSelectionProblem, selected: List[str]) -> bool:
        """Check if selection satisfies all constraints."""
        # Budget
        total_cost = sum(problem.audit_costs.get(h, 0) for h in selected)
        if total_cost > problem.budget:
            return False

        # Capacity
        if len(selected) > problem.capacity:
            return False

        # Coverage (simplified check)
        for region_id, hospital_list in problem.regions.items():
            region_selected = len([h for h in selected if h in hospital_list])
            if region_selected < problem.min_coverage.get(region_id, 0):
                return False
            if region_selected > problem.max_coverage.get(region_id, float('inf')):
                return False

        return True

    def _build_result(
        self,
        problem: AuditSelectionProblem,
        selected: List[str],
        objective: float,
        solver: str,
        is_feasible: bool
    ) -> AuditSelectionResult:
        """Build AuditSelectionResult from solution."""
        total_cost = sum(problem.audit_costs.get(h, 0) for h in selected)
        total_recovery = sum(problem.risk_scores.get(h, 0) for h in selected)

        # Coverage by region
        coverage = {}
        for region_id, hospital_list in problem.regions.items():
            coverage[region_id] = len([h for h in selected if h in hospital_list])

        return AuditSelectionResult(
            selection_id=f"SEL-{date.today().strftime('%Y%m%d')}",
            selection_date=date.today(),
            total_budget=problem.budget,
            total_capacity=problem.capacity,
            num_candidates=problem.num_variables,
            selected_providers=selected,
            num_selected=len(selected),
            total_expected_recovery=total_recovery,
            total_audit_cost=total_cost,
            solver_used=solver,
            solve_time_seconds=self._last_solve_time,
            objective_value=objective,
            is_feasible=is_feasible,
            budget_utilization=total_cost / problem.budget if problem.budget > 0 else 0,
            coverage_by_region=coverage
        )


def create_problem_from_scores(
    provider_scores_df,
    budget: float,
    capacity: int,
    min_per_region: int = 2,
    max_per_region: int = 20
) -> AuditSelectionProblem:
    """
    Create AuditSelectionProblem from provider risk scores DataFrame.

    Args:
        provider_scores_df: DataFrame with provider risk scores
        budget: Total audit budget
        capacity: Investigator capacity
        min_per_region: Minimum audits per region
        max_per_region: Maximum audits per region

    Returns:
        AuditSelectionProblem instance
    """
    hospitals = provider_scores_df['provider_id'].tolist()

    # Expected recovery = risk_score * historical average
    risk_scores = dict(zip(
        provider_scores_df['provider_id'],
        provider_scores_df.get('expected_recovery', provider_scores_df['risk_score_composite'] * 100000)
    ))

    # Audit costs
    audit_costs = dict(zip(
        provider_scores_df['provider_id'],
        provider_scores_df.get('audit_cost_estimate', 50000)
    ))

    # Build regions from state or region field
    regions = {}
    region_col = 'region_id' if 'region_id' in provider_scores_df.columns else 'state_code'
    if region_col in provider_scores_df.columns:
        for region in provider_scores_df[region_col].dropna().unique():
            region_hospitals = provider_scores_df[
                provider_scores_df[region_col] == region
            ]['provider_id'].tolist()
            regions[str(region)] = region_hospitals

    # Default coverage constraints
    min_coverage = {r: min_per_region for r in regions}
    max_coverage = {r: max_per_region for r in regions}

    return AuditSelectionProblem(
        hospitals=hospitals,
        risk_scores=risk_scores,
        audit_costs=audit_costs,
        budget=budget,
        regions=regions,
        min_coverage=min_coverage,
        max_coverage=max_coverage,
        capacity=capacity
    )
