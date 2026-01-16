# Phase 3: Quantum Optimization Module

## Status: COMPLETE

---

## Overview

Phase 3 implements the core quantum optimization components using D-Wave Ocean SDK:
1. **QUBO Audit Selection** - Constrained Quadratic Model (CQM) for optimal audit targeting
2. **QUBO Ring Discovery** - Binary Quadratic Model (BQM) for collusion detection via modularity maximization
3. **Benchmarking Framework** - Compare quantum vs classical solvers

---

## Deliverables Checklist

| Deliverable | Status | File(s) |
|-------------|--------|---------|
| QUBO Audit Selection (CQM) | COMPLETE | `src/quantum/audit_selection.py` |
| QUBO Ring Discovery (BQM) | COMPLETE | `src/quantum/ring_discovery.py` |
| Classical Fallbacks (OR-Tools, Louvain) | COMPLETE | Integrated in modules |
| Benchmarking Framework | COMPLETE | `src/quantum/benchmarking.py` |

---

## Files Created

```
src/quantum/
├── __init__.py              # Module exports
├── audit_selection.py       # QUBO CQM for audit targeting (~450 lines)
├── ring_discovery.py        # QUBO BQM for ring detection (~450 lines)
└── benchmarking.py          # Quantum vs classical benchmark (~400 lines)
```

---

## Component Details

### 1. QUBO Audit Selection (`audit_selection.py`)

Solves the constrained knapsack optimization problem:

**Mathematical Formulation (PRD Section 04.2):**
```
MAXIMIZE:   Σᵢ rᵢ × xᵢ                    (Expected fraud recovery)

SUBJECT TO:
    Σᵢ cᵢ × xᵢ ≤ B                        (Budget constraint)
    Σᵢ∈Rⱼ xᵢ ≥ Lⱼ  ∀j                    (Geographic min coverage)
    Σᵢ∈Rⱼ xᵢ ≤ Uⱼ  ∀j                    (Geographic max coverage)
    Σᵢ xᵢ ≤ K                             (Investigator capacity)
    xᵢ ∈ {0, 1}                           (Binary decision)
```

**Implementation:**
- **D-Wave CQM**: Uses `LeapHybridCQMSampler` with native constraint handling
- **OR-Tools Fallback**: SCIP MILP solver
- **Simulated Annealing**: BQM with penalty functions

**Usage:**
```python
from src.quantum import QUBOAuditSelector, create_problem_from_scores

# Create problem from provider scores
problem = create_problem_from_scores(
    provider_scores_df,
    budget=5000000,
    capacity=50
)

# Solve with D-Wave
selector = QUBOAuditSelector(use_quantum=True)
result = selector.solve(problem, solver="DWAVE_CQM")

print(f"Selected {result.num_selected} hospitals")
print(f"Expected recovery: {result.total_expected_recovery:,.0f}")
print(f"Budget utilization: {result.budget_utilization:.1%}")
```

**PRD Reference:** Section 04.2 - QUBO Audit Selection

---

### 2. QUBO Ring Discovery (`ring_discovery.py`)

Detects collusion rings using modularity maximization:

**Mathematical Formulation (PRD Section 04.3):**
```
MAXIMIZE:   Q = (1/2m) × Σᵢⱼ [Aᵢⱼ - (kᵢ × kⱼ)/(2m)] × δ(cᵢ, cⱼ)

WHERE:
    Aᵢⱼ = adjacency matrix
    kᵢ  = degree of node i
    m   = total edges
    cᵢ  = community assignment
    δ() = 1 if same community
```

**Super-Node Encoding:**
- Each graph node `i` has `k` binary variables (one per community)
- One-hot constraint: `Σc xᵢc = 1`
- Penalty function for constraint violations

**Implementation:**
- **D-Wave BQM**: Uses `LeapHybridBQMSampler`
- **Louvain Fallback**: `community` package
- **Leiden Fallback**: `leidenalg` package
- **Simulated Annealing**: Local fallback

**Usage:**
```python
from src.quantum import QUBORingDiscovery

# Build subgraph around suspicious provider
ring_detector = QUBORingDiscovery(use_quantum=True)
subgraph = ring_detector.build_suspicious_subgraph(
    trigger_provider="HOSP-MH-12345",
    claims_df=claims_df,
    depth=2
)

# Detect ring
result = ring_detector.solve(subgraph, num_communities=4)

print(f"Detected ring: {len(result.ring_nodes)} entities")
print(f"Modularity: {result.modularity_score:.4f}")
print(f"Evidence: {result.evidence_summary}")
```

**PRD Reference:** Section 04.3 - QUBO Ring-Core Discovery

---

### 3. Benchmarking Framework (`benchmarking.py`)

Compares quantum and classical solvers:

**Metrics Computed:**
| Metric | Description | Target |
|--------|-------------|--------|
| Optimality Gap | (Classical - Quantum) / Classical | < 5% |
| Time-to-Solution | Wall clock time | < 60 seconds |
| Stability | Std dev / Mean × 100 | < 2% |
| Feasibility Rate | % of runs with valid solution | > 95% |

**Usage:**
```python
from src.quantum import QuantumBenchmark, run_full_benchmark

# Run complete benchmark
audit_result, ring_result = run_full_benchmark(
    provider_scores_df,
    claims_df,
    budget=5000000,
    capacity=50
)

# Generate reports
benchmark = QuantumBenchmark()
print(benchmark.generate_report(audit_result))
print(benchmark.generate_report(ring_result))
```

**Sample Benchmark Report:**
```
================================================================================
                    QUANTUM BENCHMARK REPORT
================================================================================

Problem Type:       AUDIT_SELECTION
Problem Size:       1000
Runs per Solver:    20

SOLVER RESULTS
--------------------------------------------------------------------------------
| Solver           | Objective (mean) | Objective (std) | Time (s) | Feasible |
|------------------|------------------|-----------------|----------|----------|
| dwave_cqm        |       45,234,567 |         234,567 |    23.45 |   95.0% |
| ortools          |       45,500,000 |               0 |    45.23 |  100.0% |
| simulated_annealing |   42,345,678 |         567,890 |    12.34 |   85.0% |

PRD SUCCESS CRITERIA
--------------------------------------------------------------------------------
| Criterion                | Value    | Target   | Status |
|--------------------------|----------|----------|--------|
| Optimality Gap vs OR-Tools |  0.58% | < 5.0%   | PASS   |
| Time-to-Solution         |  23.5s | < 60s    | PASS   |
| Stability (CV)           |  0.52% | < 2.0%   | PASS   |
```

**PRD Reference:** Section 04.4 - Benchmarking Protocol

---

## D-Wave Integration

### Required Setup
1. Get API token from https://cloud.dwavesys.com/leap/
2. Add to `.env`: `DWAVE_API_TOKEN=your-token`

### Solvers Used
| Module | Solver | Purpose |
|--------|--------|---------|
| Audit Selection | `LeapHybridCQMSampler` | Native constraint handling |
| Ring Discovery | `LeapHybridBQMSampler` | Unconstrained optimization |
| Testing | `SimulatedAnnealingSampler` | Local fallback |

### Problem Size Limits (from PRD Section 04.6)
| Problem | Max Size | Strategy if Exceeded |
|---------|----------|---------------------|
| Audit Selection (CQM) | ~10,000 hospitals | Regional partitioning |
| Ring Discovery (BQM) | ~500 nodes | Hierarchical decomposition |

---

## Classical Fallbacks

All quantum modules have tested classical fallbacks:

| Quantum | Classical Primary | Classical Secondary |
|---------|-------------------|---------------------|
| D-Wave CQM | OR-Tools SCIP | Simulated Annealing |
| D-Wave BQM | Louvain | Leiden / SA |

Fallback triggers:
- D-Wave API unavailable
- Problem size exceeds limits
- No feasible solution found

---

## Usage Example

```python
from src.data import SyntheticDataGenerator
from src.models import ProviderRiskScorer
from src.quantum import (
    QUBOAuditSelector,
    QUBORingDiscovery,
    create_problem_from_scores,
    run_full_benchmark
)

# Generate data
generator = SyntheticDataGenerator(seed=42)
dataset = generator.generate_complete_dataset(num_providers=500)

# Score providers
scorer = ProviderRiskScorer()
scorer.fit(dataset["claims"], dataset["providers"])
scores_df = scorer.score_all_providers(dataset["claims"], dataset["providers"])

# QUBO Audit Selection
problem = create_problem_from_scores(scores_df, budget=2000000, capacity=30)
selector = QUBOAuditSelector(use_quantum=True)
audit_result = selector.solve(problem)

print(f"Selected {audit_result.num_selected} hospitals")
print(f"Expected recovery: INR {audit_result.total_expected_recovery:,.0f}")

# QUBO Ring Discovery
high_risk = scores_df.nlargest(1, 'risk_score_composite')['provider_id'].iloc[0]
ring_detector = QUBORingDiscovery(use_quantum=True)
subgraph = ring_detector.build_suspicious_subgraph(high_risk, dataset["claims"])
ring_result = ring_detector.solve(subgraph)

print(f"Detected ring: {len(ring_result.ring_nodes)} entities")
print(ring_result.evidence_summary)

# Run benchmark
audit_bench, ring_bench = run_full_benchmark(scores_df, dataset["claims"])
```

---

## PRD Alignment

| PRD Requirement | Implementation |
|-----------------|----------------|
| CQM Formulation (04.2.6) | `build_cqm()` in `audit_selection.py` |
| BQM Modularity (04.3.5) | `build_modularity_bqm()` in `ring_discovery.py` |
| Super-node encoding (04.3.4) | One-hot community variables |
| Penalty coefficients (04.2.8) | Auto-tuned from max objective |
| Classical fallback (04.2.7) | OR-Tools, Louvain integrated |
| Benchmarking protocol (04.4) | `QuantumBenchmark` class |
| Success criteria (04.5) | Validated in benchmark reports |

---

## Success Criteria Targets

### Audit Selection (PRD Section 04.5.1)
| Metric | Target | How We Achieve |
|--------|--------|----------------|
| Gap vs Gurobi | < 5% | D-Wave Hybrid CQM |
| Time-to-Solution | < 60s | Hybrid solver efficiency |
| Feasibility Rate | > 95% | Native constraints in CQM |
| Stability | < 2% std dev | Multiple runs, best selection |

### Ring Discovery (PRD Section 04.5.2)
| Metric | Target | How We Achieve |
|--------|--------|----------------|
| Modularity vs Louvain | >= | BQM modularity maximization |
| Community Quality | Interpretable | Evidence summary generation |
| Time-to-Solution | < 60s | Hybrid BQM solver |
| Scalability | N <= 500 | Graph size limiting |

---

## Next Steps (Phase 4)

Phase 4 will implement:
1. FastAPI REST endpoints for all services
2. Claim scoring API
3. Audit optimization API
4. Ring discovery API
5. Health and status endpoints

---

*Phase 3 Complete - Ready for Phase 4 approval*
