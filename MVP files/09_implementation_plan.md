# 09. Implementation Plan

## Phased Roadmap and Milestones

---

## 9.1 Overview

The implementation follows the three-phase approach defined in the PRD:

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          IMPLEMENTATION ROADMAP                                 │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  PHASE 1: Data + Baseline          PHASE 2: Quantum Value Add      PHASE 3: Controlled Pilot │
│  ──────────────────────           ─────────────────────────────    ────────────────────────  │
│  Weeks 0-8                        Weeks 8-12                       Months 3-6                │
│                                                                                 │
│  • Ingest historical data         • QUBO audit selection           • Shadow mode             │
│  • Build baseline fraud model     • Ring-core discovery            • Human-in-the-loop       │
│  • Provider risk score            • Benchmark vs classical         • Production decision     │
│  • Investigation dashboard        • Publish benchmark report                                 │
│  • Evidence cards                                                                            │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 9.2 Phase 1: Data + Baseline (Weeks 0-8)

### 9.2.1 Sprint Breakdown

#### Sprint 1-2 (Weeks 1-4): Data Foundation

| Task | Owner | Deliverable | Exit Criteria |
|------|-------|-------------|---------------|
| NHA/SHA data partnership | PM | Data sharing agreement | Signed MOU |
| Claims data ingestion | Data Eng | ETL pipeline | >90% coverage |
| Provider metadata import | Data Eng | Provider database | All 30K+ providers |
| Audit outcomes collection | Data Eng | Labeled dataset | >5,000 cases |
| Data quality framework | Data Eng | Validation rules | <1% error rate |

**Key Deliverables:**
```
├── data/
│   ├── raw/
│   │   ├── claims/
│   │   ├── providers/
│   │   └── audit_outcomes/
│   ├── processed/
│   │   ├── claims_cleaned.parquet
│   │   └── providers_enriched.parquet
│   └── features/
│       └── claim_features.parquet
```

#### Sprint 3-4 (Weeks 5-8): ML Models + Dashboard

| Task | Owner | Deliverable | Exit Criteria |
|------|-------|-------------|---------------|
| Feature engineering | ML Eng | 150 claim features | Documentation complete |
| Fraud model training | ML Eng | XGBoost model | PR-AUC > 0.30 |
| Provider risk scorer | ML Eng | Risk scoring module | Validated on historical |
| Model serving API | Backend | FastAPI endpoints | 100 req/sec |
| Investigation dashboard | Frontend | React dashboard | User acceptance |
| Evidence card generator | ML Eng | Explainability module | Investigator feedback |

**Key Deliverables:**
```
├── models/
│   ├── claim_fraud_v1.0.pkl
│   ├── provider_risk_v1.0.pkl
│   └── calibration/
├── api/
│   ├── claim_scoring.py
│   ├── provider_risk.py
│   └── evidence.py
└── dashboard/
    ├── src/
    └── public/
```

### 9.2.2 Phase 1 Exit Criteria

| Criterion | Target | Validation Method |
|-----------|--------|------------------|
| Data pipeline operational | >90% claim coverage | Data quality report |
| Baseline fraud model deployed | PR-AUC > 0.30 | Holdout evaluation |
| Provider risk scores | All 30K+ providers scored | Coverage report |
| Dashboard functional | User acceptance | UAT sign-off |
| Evidence cards | Investigator feedback positive | User interviews |

---

## 9.3 Phase 2: Quantum Value Add (Weeks 8-12)

### 9.3.1 Sprint Breakdown

#### Sprint 5 (Weeks 9-10): QUBO Audit Selection

| Task | Owner | Deliverable | Exit Criteria |
|------|-------|-------------|---------------|
| CQM formulation | Quantum Eng | Audit selection QUBO | Mathematical validation |
| D-Wave integration | Quantum Eng | LeapHybridCQMSampler | API working |
| Gurobi baseline | Quantum Eng | MILP implementation | Optimal solutions |
| Constraint validation | Quantum Eng | Feasibility checker | All constraints satisfied |
| Benchmark suite | Quantum Eng | Automated benchmarks | Reproducible results |

**QUBO Implementation Checklist:**
```
□ Build CQM with objective (maximize expected recovery)
□ Add budget constraint
□ Add geographic coverage constraints (min/max per region)
□ Add investigator capacity constraint
□ Tune penalty coefficients (if using BQM fallback)
□ Implement D-Wave solver with timeout handling
□ Implement Gurobi solver for comparison
□ Create benchmark harness
□ Document QUBO formulation
```

#### Sprint 6 (Weeks 11-12): Ring Discovery + Benchmarking

| Task | Owner | Deliverable | Exit Criteria |
|------|-------|-------------|---------------|
| Graph construction | Quantum Eng | Suspicious subgraph builder | Tested on sample |
| Modularity QUBO | Quantum Eng | BQM formulation | Mathematical validation |
| Super-node encoding | Quantum Eng | k-community support | k=2,3,4,5 tested |
| Louvain baseline | Quantum Eng | Classical comparison | Results documented |
| Ring extraction | Quantum Eng | Evidence generator | Interpretable output |
| Benchmark report | Quantum Eng | Published document | Peer reviewed |

**Ring Discovery Implementation Checklist:**
```
□ Implement graph builder (2-hop expansion from trigger)
□ Build modularity matrix B
□ Implement super-node encoding for k communities
□ Add one-hot constraint penalties
□ Integrate with D-Wave BQM solver
□ Implement Louvain/Leiden baselines
□ Create ring extraction logic
□ Generate evidence summaries
□ Benchmark against classical methods
```

### 9.3.2 Benchmark Report Template

```markdown
# PM-JAY Risk Profiling: Quantum Optimization Benchmark Report

## Executive Summary
- QUBO Audit Selection: X% gap vs Gurobi (target: <5%)
- Ring Discovery Modularity: X vs Louvain X (target: >=)
- Time-to-Solution: X seconds (target: <60s)

## Methodology
### Problem Instances
- Audit Selection: N=500, 1000, 2000, 5000 providers
- Ring Discovery: N=100, 200, 500 nodes

### Solvers Compared
- D-Wave LeapHybridCQMSampler / LeapHybridBQMSampler
- Gurobi MILP
- OR-Tools CP-SAT
- Simulated Annealing
- Louvain / Leiden (ring discovery)

## Results
### Audit Selection
[Tables and charts]

### Ring Discovery
[Tables and charts]

## Conclusions
[Analysis of when quantum provides advantage]

## Appendix
[Detailed methodology, code, raw results]
```

### 9.3.3 Phase 2 Exit Criteria

| Criterion | Target | Validation Method |
|-----------|--------|------------------|
| QUBO audit selection | <5% gap vs Gurobi | Benchmark suite |
| QUBO ring discovery | Modularity >= Louvain | Benchmark suite |
| Time-to-solution | <60s for N=1000 | Benchmark suite |
| Stability | <2% std dev (20 runs) | Statistical analysis |
| Benchmark report | Published | Peer review |
| Fallback mechanisms | Tested | Integration tests |

---

## 9.4 Phase 3: Controlled Pilot (Months 3-6)

### 9.4.1 Pilot Structure

```
PILOT PHASES:
─────────────
Month 3-4: Shadow Mode
  • System generates recommendations
  • Humans make actual decisions
  • Compare model vs human decisions
  • No production impact

Month 4-5: Human-in-the-Loop
  • Model recommendations shown to investigators
  • Investigators can accept/override
  • Track override reasons
  • Measure efficiency gains

Month 5-6: Controlled Production
  • Model makes routing decisions (low-risk auto-approve)
  • Human review for high-risk cases
  • Full audit selection optimization
  • Measure hit rate, leakage reduction
```

### 9.4.2 Pilot Metrics Tracking

| Metric | Shadow Mode | Human-in-Loop | Production |
|--------|-------------|---------------|------------|
| Agreement Rate | >80% | N/A | N/A |
| Override Rate | N/A | <20% | <10% |
| Audit Hit Rate | Projected | Actual | Confirmed |
| Time-to-Decision | Baseline | Improved | <4 hrs |
| Investigator Productivity | Baseline | Improved | >2x |

### 9.4.3 Rollback Criteria

| Trigger | Action |
|---------|--------|
| Agreement rate < 70% | Extend shadow mode, retrain model |
| Override rate > 30% | Analyze override patterns, adjust thresholds |
| Hit rate < 30% | Review model features, add manual review |
| False negative spike | Immediate rollback, manual review all |
| System availability < 99% | Activate fallback, investigate |

### 9.4.4 Phase 3 Exit Criteria

| Criterion | Target | Validation Method |
|-----------|--------|------------------|
| Shadow mode accuracy | >80% agreement | A/B analysis |
| Audit hit rate | >40% | Pilot audit results |
| Investigator productivity | >2x baseline | Productivity metrics |
| Review queue time | <4 hours | Operational metrics |
| Stakeholder approval | Sign-off | Production readiness review |

---

## 9.5 Resource Allocation

### 9.5.1 Team Structure

| Role | Count | Phase 1 | Phase 2 | Phase 3 |
|------|-------|---------|---------|---------|
| **ML Engineer** | 2 | Features, Models | Benchmarking | Monitoring |
| **Quantum Engineer** | 1 | - | QUBO formulation | Optimization |
| **Data Engineer** | 1 | Pipelines | - | Production ops |
| **Backend Engineer** | 1 | APIs | Integration | Scaling |
| **Frontend Engineer** | 1 | Dashboard | - | Enhancements |
| **PM** | 1 | Requirements | Coordination | Pilot mgmt |

### 9.5.2 Infrastructure

| Resource | Phase 1 | Phase 2 | Phase 3 |
|----------|---------|---------|---------|
| **Compute** | 2x m5.2xlarge | 2x m5.2xlarge | 4x m5.4xlarge |
| **Database** | PostgreSQL 200GB | PostgreSQL 500GB | PostgreSQL 1TB |
| **D-Wave Leap** | - | Professional | Professional |
| **Monitoring** | Basic | Full stack | Full stack |

### 9.5.3 Budget Estimate

| Category | Phase 1 | Phase 2 | Phase 3 | Total |
|----------|---------|---------|---------|-------|
| Personnel | ₹ X | ₹ X | ₹ X | ₹ X |
| Cloud Infrastructure | $ X | $ X | $ X | $ X |
| D-Wave Subscription | - | $ X | $ X | $ X |
| Misc (tools, licenses) | $ X | $ X | $ X | $ X |

---

## 9.6 Detailed Timeline

```
Week 1  │ Data partnership kickoff
Week 2  │ Claims ingestion pipeline
Week 3  │ Provider metadata import
Week 4  │ Audit outcomes collection
        │ ────────── MILESTONE: Data Foundation Complete ──────────
Week 5  │ Feature engineering
Week 6  │ Fraud model training
Week 7  │ Provider risk scorer, API development
Week 8  │ Dashboard, Evidence cards
        │ ────────── MILESTONE: Phase 1 Complete ──────────
Week 9  │ CQM formulation, D-Wave integration
Week 10 │ Gurobi baseline, constraint validation
Week 11 │ Ring discovery QUBO, graph construction
Week 12 │ Benchmarking, report generation
        │ ────────── MILESTONE: Phase 2 Complete ──────────
Month 3 │ Shadow mode deployment
Month 4 │ Human-in-the-loop pilot
Month 5 │ Controlled production pilot
Month 6 │ Production readiness review
        │ ────────── MILESTONE: Production Decision ──────────
```

---

## 9.7 Risk Mitigation Actions

| Risk | Mitigation | Owner |
|------|------------|-------|
| Data access delays | Parallel synthetic data development | Data Eng |
| Model underperformance | Extended feature engineering | ML Eng |
| QUBO solver issues | Classical fallback always ready | Quantum Eng |
| Pilot adoption resistance | Early stakeholder engagement | PM |
| Production scaling | Auto-scaling infrastructure | DevOps |

---

*Next: [10_risks_mitigations.md](./10_risks_mitigations.md)*
