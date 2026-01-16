"""
PM-JAY Risk Profiling Engine - Quantum Optimization Module

D-Wave QUBO solvers for audit selection and ring discovery.
"""

from .audit_selection import (
    QUBOAuditSelector,
    AuditSelectionProblem,
    create_problem_from_scores
)
from .ring_discovery import (
    QUBORingDiscovery,
    SuspiciousSubgraph
)
from .benchmarking import (
    QuantumBenchmark,
    BenchmarkResult,
    run_full_benchmark
)

__all__ = [
    # Audit Selection
    "QUBOAuditSelector",
    "AuditSelectionProblem",
    "create_problem_from_scores",
    # Ring Discovery
    "QUBORingDiscovery",
    "SuspiciousSubgraph",
    # Benchmarking
    "QuantumBenchmark",
    "BenchmarkResult",
    "run_full_benchmark"
]
