# 04. QUBO Formulations

## Mathematical Foundations for Quantum Optimization

---

## 4.1 Overview

This document provides the **precise mathematical formulations** for the two quantum optimization problems in the MVP:

1. **Audit Selection** - Constrained Quadratic Model (CQM)
2. **Ring-Core Discovery** - Binary Quadratic Model (BQM) via Modularity Maximization

---

## 4.2 QUBO Audit Selection

### 4.2.1 Problem Statement

Given a set of N hospitals with associated risk scores and audit costs, select a subset to maximize expected fraud recovery while satisfying:
- Budget constraint
- Geographic coverage constraints
- Investigator capacity constraint
- Fairness constraints

### 4.2.2 Decision Variables

```
xᵢ ∈ {0, 1}    for i = 1, ..., N

WHERE:
    xᵢ = 1  if hospital i is selected for audit
    xᵢ = 0  otherwise
```

### 4.2.3 Input Parameters

| Parameter | Symbol | Description |
|-----------|--------|-------------|
| Risk Score | rᵢ | Expected fraud recovery from hospital i (₹) |
| Audit Cost | cᵢ | Cost to audit hospital i (₹) |
| Total Budget | B | Maximum audit budget (₹) |
| Region Assignment | Rⱼ | Set of hospitals in region j |
| Min Coverage | Lⱼ | Minimum audits required in region j |
| Max Coverage | Uⱼ | Maximum audits allowed in region j |
| Capacity | K | Total investigator capacity |

### 4.2.4 Objective Function

```
MAXIMIZE:   f(x) = Σᵢ rᵢ × xᵢ

(Maximize total expected fraud recovery)
```

### 4.2.5 Constraints

**C1: Budget Constraint**
```
Σᵢ cᵢ × xᵢ ≤ B
```

**C2: Geographic Coverage (Lower Bound)**
```
Σᵢ∈Rⱼ xᵢ ≥ Lⱼ    for each region j = 1, ..., M
```

**C3: Geographic Coverage (Upper Bound)**
```
Σᵢ∈Rⱼ xᵢ ≤ Uⱼ    for each region j = 1, ..., M
```

**C4: Investigator Capacity**
```
Σᵢ xᵢ ≤ K
```

### 4.2.6 CQM Formulation (D-Wave Ocean)

```python
import dimod
from dimod import ConstrainedQuadraticModel, Binary

def build_audit_selection_cqm(
    hospitals: list,
    risk_scores: dict,      # {hospital_id: risk_score}
    audit_costs: dict,      # {hospital_id: cost}
    budget: float,
    regions: dict,          # {region_id: [hospital_ids]}
    min_coverage: dict,     # {region_id: min_count}
    max_coverage: dict,     # {region_id: max_count}
    capacity: int
) -> ConstrainedQuadraticModel:
    """
    Build Constrained Quadratic Model for audit selection.
    
    Returns:
        CQM ready for D-Wave LeapHybridCQMSampler
    """
    cqm = ConstrainedQuadraticModel()
    
    # Create binary variables
    x = {h: Binary(f"x_{h}") for h in hospitals}
    
    # OBJECTIVE: Maximize expected fraud recovery
    # (Note: CQM minimizes, so we negate)
    objective = -sum(risk_scores[h] * x[h] for h in hospitals)
    cqm.set_objective(objective)
    
    # C1: Budget constraint
    budget_expr = sum(audit_costs[h] * x[h] for h in hospitals)
    cqm.add_constraint(budget_expr <= budget, label="budget")
    
    # C2 & C3: Geographic coverage constraints
    for region_id, hospital_list in regions.items():
        region_sum = sum(x[h] for h in hospital_list)
        
        # Lower bound
        if min_coverage.get(region_id, 0) > 0:
            cqm.add_constraint(
                region_sum >= min_coverage[region_id],
                label=f"min_coverage_{region_id}"
            )
        
        # Upper bound
        if max_coverage.get(region_id, float('inf')) < float('inf'):
            cqm.add_constraint(
                region_sum <= max_coverage[region_id],
                label=f"max_coverage_{region_id}"
            )
    
    # C4: Investigator capacity
    total_selected = sum(x[h] for h in hospitals)
    cqm.add_constraint(total_selected <= capacity, label="capacity")
    
    return cqm


def solve_audit_selection(cqm, time_limit=60):
    """
    Solve CQM using D-Wave hybrid solver with fallback.
    """
    from dwave.system import LeapHybridCQMSampler
    
    sampler = LeapHybridCQMSampler()
    sampleset = sampler.sample_cqm(cqm, time_limit=time_limit)
    
    # Get best feasible solution
    feasible = sampleset.filter(lambda s: s.is_feasible)
    
    if len(feasible) > 0:
        best = feasible.first
        return {
            "status": "optimal",
            "selected_hospitals": [
                var.split("_")[1] 
                for var, val in best.sample.items() 
                if val == 1
            ],
            "objective_value": -best.energy,  # Negate back
            "is_feasible": True
        }
    else:
        return {"status": "infeasible", "selected_hospitals": []}
```

### 4.2.7 Alternative: QUBO Formulation with Penalty Functions

For systems without native constraint support, convert to QUBO with penalties:

```
MINIMIZE:   E(x) = -Σᵢ rᵢ × xᵢ                           # Objective (negated for minimization)
                  + λ₁ × (Σᵢ cᵢ × xᵢ - B - s₁)²          # Budget penalty
                  + λ₂ × Σⱼ (Σᵢ∈Rⱼ xᵢ - Lⱼ + s₂ⱼ)²      # Min coverage penalty
                  + λ₃ × Σⱼ (Σᵢ∈Rⱼ xᵢ - Uⱼ - s₃ⱼ)²      # Max coverage penalty
                  + λ₄ × (Σᵢ xᵢ - K - s₄)²               # Capacity penalty

WHERE:
    s₁, s₂ⱼ, s₃ⱼ, s₄ are slack variables (binary-encoded)
    λ₁, λ₂, λ₃, λ₄ are penalty coefficients
```

### 4.2.8 Penalty Coefficient Selection

| Constraint | Penalty (λ) | Rationale |
|------------|-------------|-----------|
| Budget | 1.5 × max(rᵢ) | Must dominate objective |
| Min Coverage | 1.2 × max(rᵢ) | Important but soft |
| Max Coverage | 1.0 × max(rᵢ) | Fairness constraint |
| Capacity | 1.5 × max(rᵢ) | Hard constraint |

**Empirical Tuning Strategy:**
```python
def tune_penalty_coefficients(problem, validation_set):
    """
    Grid search for optimal penalty coefficients.
    """
    best_feasibility = 0
    best_lambdas = None
    
    for lambda_budget in [1.0, 1.5, 2.0]:
        for lambda_coverage in [0.8, 1.0, 1.2]:
            lambdas = {
                "budget": lambda_budget * max(problem.risk_scores.values()),
                "coverage": lambda_coverage * max(problem.risk_scores.values())
            }
            
            qubo = build_qubo_with_penalties(problem, lambdas)
            solutions = solve_qubo(qubo, num_runs=20)
            feasibility = compute_feasibility_rate(solutions, problem)
            
            if feasibility > best_feasibility:
                best_feasibility = feasibility
                best_lambdas = lambdas
    
    return best_lambdas
```

---

## 4.3 QUBO Ring-Core Discovery

### 4.3.1 Problem Statement

Given a suspicious subgraph G = (V, E) of providers, beneficiaries, doctors, labs, and pharmacies, find the community structure that maximizes modularity to identify the tightest fraud ring.

### 4.3.2 Graph Construction

```python
def build_suspicious_subgraph(
    suspicious_provider: str,
    claims_df: pd.DataFrame,
    depth: int = 2
) -> nx.Graph:
    """
    Build local graph around suspicious provider.
    
    Nodes:
        - Providers (hospitals)
        - Beneficiaries (patients)
        - Doctors (attending physicians)
        - Labs (diagnostic centers)
        - Pharmacies (dispensing entities)
    
    Edges:
        - Provider-Beneficiary: claim relationship
        - Provider-Doctor: employment/referral
        - Beneficiary-Lab: diagnostic relationship
        - Etc.
    """
    G = nx.Graph()
    
    # Add provider node
    G.add_node(suspicious_provider, type="provider")
    
    # BFS expansion
    visited = {suspicious_provider}
    frontier = [suspicious_provider]
    
    for _ in range(depth):
        new_frontier = []
        for node in frontier:
            # Find connected entities
            connected = find_connected_entities(node, claims_df)
            for entity, edge_weight in connected:
                if entity not in visited:
                    G.add_node(entity, type=get_entity_type(entity))
                    G.add_edge(node, entity, weight=edge_weight)
                    visited.add(entity)
                    new_frontier.append(entity)
        frontier = new_frontier
    
    return G
```

### 4.3.3 Modularity Maximization

**Modularity Definition:**
```
Q = (1/2m) × Σᵢⱼ [Aᵢⱼ - (kᵢ × kⱼ)/(2m)] × δ(cᵢ, cⱼ)

WHERE:
    Aᵢⱼ = adjacency matrix element (1 if edge, 0 otherwise)
    kᵢ  = degree of node i
    m   = total number of edges
    cᵢ  = community assignment of node i
    δ(cᵢ, cⱼ) = 1 if cᵢ == cⱼ, else 0
```

### 4.3.4 QUBO Formulation for k Communities

**Super-Node Encoding:**

For k communities, each graph node i is represented by k binary variables:
```
xᵢₖ ∈ {0, 1}    for node i, community k

WHERE:
    xᵢₖ = 1  if node i is assigned to community k
    xᵢₖ = 0  otherwise
```

**One-Hot Constraint:**
```
Σₖ xᵢₖ = 1    for each node i

(Each node must be in exactly one community)
```

**Modularity as QUBO:**
```
MAXIMIZE:   Q = Σᵢⱼ Σₖ Bᵢⱼ × xᵢₖ × xⱼₖ

WHERE:
    Bᵢⱼ = Aᵢⱼ - (kᵢ × kⱼ)/(2m)   (modularity matrix)
```

**Complete QUBO with Penalty:**
```
MINIMIZE:   E(x) = -Σᵢⱼ Σₖ Bᵢⱼ × xᵢₖ × xⱼₖ           # Modularity (negated)
                  + P × Σᵢ (Σₖ xᵢₖ - 1)²             # One-hot penalty

WHERE:
    P = penalty coefficient (typically 2 × max|Bᵢⱼ|)
```

### 4.3.5 Implementation

```python
import numpy as np
import networkx as nx
import dimod
from dimod import BinaryQuadraticModel

def build_modularity_qubo(
    G: nx.Graph,
    num_communities: int = 2,
    penalty_strength: float = None
) -> BinaryQuadraticModel:
    """
    Build QUBO for modularity maximization.
    
    Based on: Negre et al. (2020) "Detecting multiple communities 
              using quantum annealing on the D-Wave system"
    
    Args:
        G: NetworkX graph
        num_communities: Number of communities (k)
        penalty_strength: One-hot penalty (auto-computed if None)
    
    Returns:
        BinaryQuadraticModel ready for D-Wave
    """
    nodes = list(G.nodes())
    n = len(nodes)
    k = num_communities
    m = G.number_of_edges()
    
    # Compute modularity matrix B
    A = nx.adjacency_matrix(G).toarray()
    degrees = np.array([G.degree(node) for node in nodes])
    B = A - np.outer(degrees, degrees) / (2 * m)
    
    # Auto-compute penalty if not provided
    if penalty_strength is None:
        penalty_strength = 2 * np.max(np.abs(B))
    
    # Build QUBO
    linear = {}
    quadratic = {}
    
    # Variable naming: "node_i_comm_k"
    def var_name(node_idx, comm_idx):
        return f"{nodes[node_idx]}_c{comm_idx}"
    
    # Modularity terms (quadratic between same-community assignments)
    for i in range(n):
        for j in range(i + 1, n):
            for c in range(k):
                vi = var_name(i, c)
                vj = var_name(j, c)
                # Negate B for minimization
                quadratic[(vi, vj)] = quadratic.get((vi, vj), 0) - B[i, j]
    
    # One-hot penalty: P × (Σₖ xᵢₖ - 1)²
    # Expands to: P × (Σₖ xᵢₖ² - 2×Σₖ xᵢₖ + 1)
    #           = P × (Σₖ xᵢₖ - 2×Σₖ xᵢₖ + 1)  [since x² = x for binary]
    #           = P × (-Σₖ xᵢₖ + 1 + Σₖ≠ₗ xᵢₖ×xᵢₗ)
    
    for i in range(n):
        # Linear terms: -P for each variable
        for c in range(k):
            vi = var_name(i, c)
            linear[vi] = linear.get(vi, 0) - penalty_strength
        
        # Quadratic terms: +2P for each pair within same node
        for c1 in range(k):
            for c2 in range(c1 + 1, k):
                vi1 = var_name(i, c1)
                vi2 = var_name(i, c2)
                quadratic[(vi1, vi2)] = quadratic.get((vi1, vi2), 0) + 2 * penalty_strength
    
    # Create BQM
    bqm = BinaryQuadraticModel(linear, quadratic, 0.0, dimod.BINARY)
    
    return bqm


def solve_ring_discovery(bqm, num_reads=1000):
    """
    Solve modularity QUBO using D-Wave hybrid solver.
    """
    from dwave.system import LeapHybridBQMSampler
    
    sampler = LeapHybridBQMSampler()
    sampleset = sampler.sample(bqm, time_limit=60)
    
    best = sampleset.first
    
    # Parse community assignments
    communities = {}
    for var, val in best.sample.items():
        if val == 1:
            parts = var.rsplit("_c", 1)
            node = parts[0]
            comm = int(parts[1])
            communities[node] = comm
    
    return {
        "communities": communities,
        "energy": best.energy,
        "num_communities": len(set(communities.values()))
    }


def extract_fraud_ring(communities: dict, graph: nx.Graph):
    """
    Extract the most suspicious community as the fraud ring.
    
    Criteria:
        - Highest internal edge density
        - Contains the original suspicious provider
        - Smallest community with significant connections
    """
    # Group nodes by community
    comm_nodes = {}
    for node, comm in communities.items():
        comm_nodes.setdefault(comm, []).append(node)
    
    # Score each community
    scores = {}
    for comm, nodes in comm_nodes.items():
        subgraph = graph.subgraph(nodes)
        density = nx.density(subgraph)
        avg_degree = sum(dict(subgraph.degree()).values()) / len(nodes)
        scores[comm] = density * avg_degree
    
    # Return highest-scoring community
    best_comm = max(scores, key=scores.get)
    
    return {
        "ring_nodes": comm_nodes[best_comm],
        "ring_score": scores[best_comm],
        "evidence": f"These {len(comm_nodes[best_comm])} entities form the tightest suspicious loop"
    }
```

---

## 4.4 Benchmarking Protocol

### 4.4.1 Audit Selection Benchmarks

```python
def benchmark_audit_selection(problem_instance):
    """
    Compare D-Wave vs classical solvers.
    """
    results = {}
    
    # D-Wave Hybrid CQM
    t_start = time.time()
    dwave_result = solve_with_dwave_cqm(problem_instance)
    results["dwave"] = {
        "objective": dwave_result["objective_value"],
        "time": time.time() - t_start,
        "feasible": dwave_result["is_feasible"]
    }
    
    # Gurobi MILP
    t_start = time.time()
    gurobi_result = solve_with_gurobi(problem_instance)
    results["gurobi"] = {
        "objective": gurobi_result["objective_value"],
        "time": time.time() - t_start,
        "optimal_gap": gurobi_result["gap"]
    }
    
    # OR-Tools
    t_start = time.time()
    ortools_result = solve_with_ortools(problem_instance)
    results["ortools"] = {
        "objective": ortools_result["objective_value"],
        "time": time.time() - t_start
    }
    
    # Compute metrics
    best_classical = max(results["gurobi"]["objective"], 
                         results["ortools"]["objective"])
    
    gap = (best_classical - results["dwave"]["objective"]) / best_classical * 100
    
    return {
        "results": results,
        "dwave_gap_vs_classical": gap,
        "dwave_speedup": results["gurobi"]["time"] / results["dwave"]["time"]
    }
```

### 4.4.2 Ring Discovery Benchmarks

```python
def benchmark_ring_discovery(graph):
    """
    Compare QUBO modularity vs classical community detection.
    """
    import community as community_louvain
    
    results = {}
    
    # QUBO Modularity (D-Wave)
    bqm = build_modularity_qubo(graph, num_communities=4)
    t_start = time.time()
    qubo_result = solve_ring_discovery(bqm)
    qubo_modularity = nx.algorithms.community.modularity(
        graph, 
        [set(n for n, c in qubo_result["communities"].items() if c == k) 
         for k in range(qubo_result["num_communities"])]
    )
    results["qubo_dwave"] = {
        "modularity": qubo_modularity,
        "time": time.time() - t_start,
        "num_communities": qubo_result["num_communities"]
    }
    
    # Louvain (Classical)
    t_start = time.time()
    louvain_partition = community_louvain.best_partition(graph)
    louvain_modularity = community_louvain.modularity(louvain_partition, graph)
    results["louvain"] = {
        "modularity": louvain_modularity,
        "time": time.time() - t_start,
        "num_communities": len(set(louvain_partition.values()))
    }
    
    # Leiden (Classical)
    import leidenalg
    import igraph as ig
    
    ig_graph = ig.Graph.from_networkx(graph)
    t_start = time.time()
    leiden_partition = leidenalg.find_partition(ig_graph, leidenalg.ModularityVertexPartition)
    results["leiden"] = {
        "modularity": leiden_partition.modularity,
        "time": time.time() - t_start,
        "num_communities": len(leiden_partition)
    }
    
    return results
```

---

## 4.5 Success Criteria

### 4.5.1 Audit Selection

| Metric | Target | Measurement |
|--------|--------|-------------|
| Objective Gap vs Gurobi | < 5% | (Gurobi - DWave) / Gurobi |
| Time-to-Solution | < 60s | Wall clock time |
| Feasibility Rate | > 95% | Solutions satisfying all constraints |
| Stability | < 2% std dev | Across 20 runs |

### 4.5.2 Ring Discovery

| Metric | Target | Measurement |
|--------|--------|-------------|
| Modularity vs Louvain | >= | Direct comparison |
| Community Quality | Interpretable | Human review |
| Time-to-Solution | < 60s | Wall clock time |
| Scalability | N <= 500 | Max graph nodes per run |

---

## 4.6 Known Limitations

### 4.6.1 Problem Size Constraints

- **Audit Selection CQM**: ~10,000 variables practical limit
- **Modularity BQM**: ~500 nodes × k communities = ~2,000 variables

### 4.6.2 Mitigation Strategies

1. **Regional Partitioning**: Solve per-region subproblems, then merge
2. **Hierarchical Decomposition**: Coarse communities first, then refine
3. **Hybrid Warm-Starting**: Use classical heuristic solution as initial state

---

*Next: [05_data_model.md](./05_data_model.md)*
