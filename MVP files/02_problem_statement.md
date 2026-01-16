# 02. Problem Statement

## PM-JAY Fraud Detection: The Optimization Challenge

---

## 2.1 Core Problem Definition

### The Central Question

> **How can we predict which claims/providers are likely fraud/high-leakage, prioritize audits under budget constraints, and generate explainable evidence packages—using graph + constraint optimization that scales to India's healthcare volumes?**

### Problem Decomposition

```
┌──────────────────────────────────────────────────────────────────────────┐
│                         PM-JAY FRAUD PROBLEM                             │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  PREDICTION PROBLEM              OPTIMIZATION PROBLEM                    │
│  ─────────────────              ────────────────────                    │
│                                                                          │
│  Given: Historical claims,      Given: Risk scores, budget B,           │
│         audit outcomes,                constraints C                     │
│         provider metadata                                                │
│                                                                          │
│  Predict: P(fraud | claim)      Optimize: Select audit targets          │
│           P(high-risk | provider)         to maximize recovery          │
│                                           subject to constraints         │
│                                                                          │
│  Method: Classical ML           Method: QUBO / Quantum Annealing        │
│          (XGBoost, LightGBM)             (D-Wave Hybrid Solvers)        │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 2.2 PM-JAY Scheme Overview

### Scale Statistics

| Metric | Value | Implication |
|--------|-------|-------------|
| Beneficiaries | 55+ crore | Massive transaction volume |
| Empaneled Hospitals | 30,000+ | Large optimization search space |
| Annual Claims | Millions | Rich training data |
| Coverage | 1,949 packages | Complex procedure landscape |
| States/UTs | 33 | Geographic diversity |

### Scheme Structure

```
┌─────────────┐    Claims    ┌─────────────┐    Reimburse    ┌─────────────┐
│  Beneficiary │ ──────────► │   Hospital   │ ──────────────► │   SHA/NHA   │
│  (Patient)   │             │  (Provider)  │                 │   (Payer)   │
└─────────────┘              └─────────────┘                  └─────────────┘
       │                            │                               │
       │                            │                               │
       ▼                            ▼                               ▼
  Aadhaar-linked           ICD/Procedure codes              Audit/Investigation
  identity                 Pre-auth requests                 Fraud detection
```

---

## 2.3 Fraud Typology in PM-JAY

### Provider-Side Fraud (Primary Focus)

| Fraud Type | Description | Detection Signal |
|------------|-------------|------------------|
| **Phantom Claims** | Billing for services not rendered | No corresponding beneficiary activity |
| **Upcoding** | Billing higher-cost procedures | Procedure code anomalies |
| **Unbundling** | Splitting bundled services | Multiple claims same day |
| **Unnecessary Services** | Procedures not medically justified | Clinical plausibility |
| **Duplicate Billing** | Same service billed twice | Exact claim matching |

### Collusion Fraud (Ring Detection Focus)

| Pattern | Entities Involved | Graph Structure |
|---------|-------------------|-----------------|
| **Provider-Beneficiary Ring** | Hospital + fake patients | Star topology |
| **Referral Kickback** | Doctor → Hospital → Lab | Chain topology |
| **Multi-Provider Ring** | Multiple hospitals sharing patients | Clique structure |

---

## 2.4 Why India is Uniquely Positioned

### Comparative Advantage

| Factor | India (PM-JAY) | US (Medicare) | Implication |
|--------|----------------|---------------|-------------|
| **Identity Linkage** | Aadhaar (universal) | SSN (fragmented) | Better graph construction |
| **Digital Infrastructure** | PM-JAY IT backbone | Multiple systems | Cleaner data access |
| **Provider Heterogeneity** | Public + private + tier-2/3/4 | Relatively uniform | Complex optimization landscape |
| **Central Authority** | NHA (single payer) | CMS + private insurers | Unified decision-making |

### India-First Opportunity

```
INDIA ADVANTAGE = Scale + Identity + Heterogeneity + Digital Infrastructure
                        ↓
                  IDEAL FOR QUANTUM OPTIMIZATION
                        ↓
                  - Large search space (N > 10,000 hospitals)
                  - Complex constraint structure
                  - Graph-heavy problem (provider networks)
```

---

## 2.5 Current State Pain Points

### Investigation Challenges

| Pain Point | Current State | Impact |
|------------|---------------|--------|
| **Manual Targeting** | Rule-based, intuition-driven | Low hit rate (~20-25%) |
| **Resource Constraints** | Limited investigators | Can only audit ~5% of flagged |
| **False Positives** | High rate (~40-50%) | Provider friction, wasted effort |
| **Collusion Detection** | Post-hoc, reactive | Rings operate for months |
| **Evidence Preparation** | Manual compilation | Days per case |

### Optimization Gap

```
CURRENT APPROACH:
  - Sort hospitals by risk score
  - Pick top N within budget
  - Ignore geographic/fairness constraints

PROBLEMS:
  - Suboptimal selection (greedy ≠ optimal)
  - Concentration in high-risk regions
  - Fairness violations
  - No constraint satisfaction guarantee
```

---

## 2.6 The Optimization Problems

### Problem 1: Audit Selection (Constrained Knapsack)

**Formal Definition:**

```
MAXIMIZE:   Σᵢ rᵢ × xᵢ                    # Expected fraud recovery

SUBJECT TO:
            Σᵢ cᵢ × xᵢ ≤ B                # Budget constraint
            Σᵢ∈Rⱼ xᵢ ≥ Lⱼ  ∀j           # Geographic coverage (lower bound)
            Σᵢ∈Rⱼ xᵢ ≤ Uⱼ  ∀j           # Geographic coverage (upper bound)
            Σᵢ xᵢ ≤ K                     # Investigator capacity
            xᵢ ∈ {0, 1}                   # Binary decision

WHERE:
            rᵢ = expected fraud recovery from hospital i
            cᵢ = audit cost for hospital i
            B  = total budget
            Rⱼ = set of hospitals in region j
            K  = total investigator capacity
```

**Why This is Hard:**
- Multiple constraints → cannot use simple greedy
- Binary variables → combinatorial explosion
- N = 10,000+ hospitals → 2^10000 possible selections

### Problem 2: Ring-Core Discovery (Modularity Maximization)

**Formal Definition:**

```
MAXIMIZE:   Q = (1/2m) Σᵢⱼ [Aᵢⱼ - (kᵢkⱼ/2m)] δ(cᵢ, cⱼ)

WHERE:
            Aᵢⱼ = adjacency matrix (1 if edge between i,j)
            kᵢ  = degree of node i
            m   = total edges
            cᵢ  = community assignment of node i
            δ() = 1 if same community, 0 otherwise

SUBJECT TO:
            Each node assigned to exactly one community
            (one-hot encoding via super-nodes)
```

**Why This is Hard:**
- NP-hard for optimal solution
- Exponential community assignments
- Graph structure varies per suspicious cluster

---

## 2.7 Business Impact Quantification

### Direct Impact

| Metric | Conservative | Moderate | Optimistic |
|--------|--------------|----------|------------|
| Leakage Reduction | 10% | 20% | 30% |
| On ₹10,000 Cr claims | ₹1,000 Cr | ₹2,000 Cr | ₹3,000 Cr |

### Operational Impact

| Metric | Current | Target | Improvement |
|--------|---------|--------|-------------|
| Audit ROI | ₹3-4 per ₹1 spent | ₹8-10 per ₹1 | 2.5x |
| Cases/Investigator/Day | 3-4 | 6-8 | 2x |
| Time-to-Evidence | 2-3 days | 4 hours | 6x faster |

---

## 2.8 Success Definition

### What Success Looks Like

```
BEFORE (Current State):
┌────────────────────────────────────────────────────────────────┐
│ • Manual audit selection → Low hit rate                        │
│ • Reactive fraud detection → Rings operate for months          │
│ • Fragmented evidence → Slow investigations                    │
│ • Resource inefficiency → High false positive rate             │
└────────────────────────────────────────────────────────────────┘

AFTER (Target State):
┌────────────────────────────────────────────────────────────────┐
│ • Optimized audit selection → >40% hit rate                    │
│ • Proactive ring detection → Early intervention                │
│ • Automated evidence cards → Hours, not days                   │
│ • Constraint-aware targeting → Fair, efficient, compliant      │
└────────────────────────────────────────────────────────────────┘
```

---

## 2.9 Scope Boundaries

### In Scope (MVP)

| Component | Description |
|-----------|-------------|
| Claim Fraud Prediction | Binary classification per claim |
| Provider Risk Scoring | Rolling 30/90-day risk scores |
| QUBO Audit Selection | Constrained optimization for audit targeting |
| QUBO Ring Discovery | Community detection in suspicious clusters |
| Evidence Package | Automated investigator-ready cards |

### Out of Scope (Future)

| Component | Reason |
|-----------|--------|
| Real-time streaming | Complexity; batch sufficient for MVP |
| Multi-scheme (CGHS, ESIC) | Data access; prove PM-JAY first |
| VQC/Quantum Kernels | MEDIUM feasibility; not MVP dependency |
| Quantum Monte Carlo | 2029+ technology |

---

*Next: [03_solution_architecture.md](./03_solution_architecture.md)*
