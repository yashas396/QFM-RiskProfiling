# 01. Executive Summary

## PM-JAY Claims Risk Profiling & Smart Audit Targeting Engine

---

## 1.1 Product Vision

Build a **hybrid quantum-classical Targeting & Prediction system** for Ayushman Bharat (PM-JAY) that:

1. **Predicts** which claims/providers are likely fraudulent or high-leakage
2. **Optimizes** audit selection under budget, geographic, and fairness constraints
3. **Discovers** collusion rings in provider-beneficiary networks
4. **Generates** explainable evidence packages for investigators

---

## 1.2 What We Build

### Core Capabilities

| Capability | Type | Technology |
|------------|------|------------|
| Claim Fraud Probability | Prediction | Classical ML (XGBoost) |
| Provider Risk Score | Prediction | Classical ML (Time-series) |
| Audit Selection | Optimization | **QUBO / D-Wave Hybrid** |
| Ring-Core Discovery | Optimization | **QUBO / Modularity Max** |
| Evidence Cards | Explainability | SHAP + Rule Engine |

### System Outputs

```
┌─────────────────────────────────────────────────────────────────┐
│                    PM-JAY Risk Profiling Engine                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  INPUTS                          OUTPUTS                        │
│  ──────                          ───────                        │
│  • Claims data                   • Claim fraud score (0-1)      │
│  • Provider metadata             • Provider risk score          │
│  • Beneficiary history           • Audit target list            │
│  • Audit budget                  • Collusion ring evidence      │
│  • Geographic constraints        • Investigation evidence cards │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 1.3 Target Users

### Primary Users

| User | Role | Key Needs |
|------|------|-----------|
| **NHA/SHA Administrators** | Scheme management | Leakage reduction, audit ROI |
| **Investigation Teams** | Fraud investigation | Evidence packages, prioritized targets |
| **TPAs/Insurers** | Claims processing | Real-time risk scores, auto-routing |

### Secondary Users

| User | Role | Key Needs |
|------|------|-----------|
| **Hospitals/Networks** | Compliance | Self-assessment, denial reduction |
| **Policy Teams** | Scheme design | Leakage patterns, policy recommendations |

---

## 1.4 Business Impact

### Quantified Benefits

| Metric | Current State | Target State | Impact |
|--------|---------------|--------------|--------|
| Fraud Detection Rate | ~15-20% | >40% | **2x improvement** |
| Audit Hit Rate | ~20-25% | >40% | **₹ direct recovery** |
| Investigator Productivity | 3-4 cases/day | 6-8 cases/day | **2x throughput** |
| False Positive Rate | ~40-50% | <30% | **Reduced friction** |

### Strategic Value

1. **Direct ₹ Impact**: 20%+ leakage reduction on ₹thousands of crores annual claims
2. **Operational Efficiency**: 2x investigator productivity
3. **Scheme Sustainability**: Improved financial health enables coverage expansion
4. **QGAI Positioning**: Government/public sector quantum applications

---

## 1.5 Why Quantum?

### Problem Characteristics Favoring Quantum Optimization

| Characteristic | Audit Selection | Ring Discovery |
|----------------|-----------------|----------------|
| **Decision Type** | Binary (audit/don't audit) | Binary (in-community/not) |
| **Problem Class** | Constrained Knapsack | Modularity Maximization |
| **Complexity** | NP-hard | NP-hard |
| **Scale** | N=1,000-10,000 hospitals | N=100-1,000 entities per cluster |
| **Constraints** | Multiple (budget, geo, fairness) | One-hot encoding |

### Quantum Advantage Hypothesis

- **Audit Selection**: QUBO with D-Wave hybrid solvers can match/beat Gurobi at scale with faster time-to-solution
- **Ring Discovery**: Modularity maximization via QUBO proven effective (AWS Braket, 2023)

### Fallback Strategy

All quantum modules have classical fallbacks:
- Audit Selection → Gurobi MILP / OR-Tools
- Ring Discovery → Louvain / Leiden algorithms

---

## 1.6 Success Criteria

### Phase 1 Exit Criteria (Week 8)

- [ ] Data pipeline operational (>90% claim coverage)
- [ ] Baseline fraud model PR-AUC > 0.30
- [ ] Investigation dashboard deployed

### Phase 2 Exit Criteria (Week 12)

- [ ] QUBO audit selection < 5% gap vs Gurobi
- [ ] QUBO ring discovery modularity >= Louvain
- [ ] Benchmark report published

### Phase 3 Exit Criteria (Month 6)

- [ ] Shadow mode accuracy > 80% agreement with human decisions
- [ ] Audit hit rate > 40% in pilot cohort
- [ ] Production readiness approved

---

## 1.7 Key Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Data quality issues | High | High | Robust preprocessing, missing value handling |
| Quantum solver underperformance | Medium | Medium | Classical fallbacks always available |
| NHA data access delays | Medium | High | Synthetic data for development |
| Model drift | Medium | Medium | Continuous monitoring, retraining pipeline |

---

## 1.8 Timeline Summary

```
Month 1-2     │ Phase 1: Data + Baseline
              │ ├── Data ingestion
              │ ├── Baseline ML models
              │ └── Dashboard MVP
              │
Month 3       │ Phase 2: Quantum Value Add
              │ ├── QUBO audit selection
              │ ├── QUBO ring discovery
              │ └── Benchmarking
              │
Month 4-6    │ Phase 3: Controlled Pilot
              │ ├── Shadow mode
              │ ├── Human-in-the-loop
              │ └── Production decision
```

---

## 1.9 Investment Ask

| Category | Estimate |
|----------|----------|
| Engineering (3 FTE × 6 months) | ₹ X |
| D-Wave Leap Subscription | $X/month |
| Cloud Infrastructure | $X/month |
| Data Partnership (NHA) | TBD |

---

*Next: [02_problem_statement.md](./02_problem_statement.md)*
