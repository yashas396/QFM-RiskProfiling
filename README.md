# PM-JAY Claims Risk Profiling & Smart Audit Targeting Engine

## Hybrid Quantum-Classical System for India's Public Health Insurance Infrastructure

**Version:** 2.0 (Production-Ready PRD)  
**Date:** January 2026  
**Organization:** Quantum Gandiva AI (QGAI) - Quantum Financial Modelling Division  
**Classification:** Internal - Confidential

---

## ✅ PRD Validation Summary

This PRD has been validated against the authoritative source document and enriched with:

| Validation Area | Status | Notes |
|----------------|--------|-------|
| **MVP Scope Alignment** | ✅ Complete | Strictly follows Targeting & Optimization use case |
| **QUBO Formulations** | ✅ Complete | Mathematical formulations with D-Wave Ocean code |
| **Production Standards** | ✅ Complete | API specs, data models, evaluation framework |
| **Open Source Inspiration** | ✅ Complete | Referenced healthcare fraud projects, D-Wave examples |
| **Quantum Problem Justification** | ✅ Complete | Audit selection (constrained knapsack) + Ring discovery (modularity) |
| **Classical Fallback** | ✅ Complete | Gurobi/OR-Tools/Louvain always available |
| **Benchmarking Protocol** | ✅ Complete | <5% gap target, <60s time, <2% stability |

### Key Quantum Problems Addressed

1. **QUBO Audit Selection (HIGH Feasibility)**
   - Formulation: Constrained Quadratic Model (CQM)
   - Solver: D-Wave LeapHybridCQMSampler
   - Problem: Binary optimization with budget/geographic/capacity constraints

2. **QUBO Ring-Core Discovery (HIGH Feasibility)**
   - Formulation: Binary Quadratic Model (BQM) via modularity maximization
   - Solver: D-Wave LeapHybridBQMSampler
   - Problem: Community detection in provider-beneficiary networks

---

## 📋 Document Structure

| Document | Description |
|----------|-------------|
| [01_executive_summary.md](./01_executive_summary.md) | High-level overview and business case |
| [02_problem_statement.md](./02_problem_statement.md) | Detailed problem definition and India context |
| [03_solution_architecture.md](./03_solution_architecture.md) | System architecture and component design |
| [04_qubo_formulations.md](./04_qubo_formulations.md) | **Core quantum optimization mathematics** |
| [05_data_model.md](./05_data_model.md) | Data schemas, pipelines, and storage |
| [06_classical_ml_pipeline.md](./06_classical_ml_pipeline.md) | ML models, features, and training |
| [07_api_specification.md](./07_api_specification.md) | REST API endpoints and contracts |
| [08_evaluation_framework.md](./08_evaluation_framework.md) | Metrics, benchmarks, and success criteria |
| [09_implementation_plan.md](./09_implementation_plan.md) | Phased roadmap and milestones |
| [10_risks_mitigations.md](./10_risks_mitigations.md) | Risk assessment and mitigation strategies |

---

## 🎯 MVP Scope Definition

### In Scope (Targeting & Optimization)

1. **QUBO Audit Selection** - Constrained binary optimization for hospital audit targeting
2. **QUBO Ring-Core Discovery** - Graph-based collusion detection via modularity maximization
3. **Classical Fraud Prediction** - Gradient boosting models for claim/provider risk scoring
4. **Evidence Package Generation** - Explainable outputs for investigators

### Out of Scope (Future Phases)

- Quantum kernels/VQC for rare-event classification
- Quantum Monte Carlo for tail-loss estimation
- Real-time streaming fraud detection
- Multi-scheme extension (CGHS, ESIC)

---

## 🔬 Quantum Problem Justification

### Why QUBO for Audit Selection?

The audit selection problem is fundamentally a **constrained knapsack optimization**:
- **Decision variables**: Binary (audit hospital i or not)
- **Objective**: Maximize expected fraud recovery
- **Constraints**: Budget, geographic coverage, fairness, investigator capacity

This maps directly to QUBO/CQM formulations solved by D-Wave hybrid solvers.

### Why QUBO for Ring Discovery?

Collusion ring detection is a **community detection / modularity maximization** problem:
- **NP-hard** for optimal solutions
- **Graph structure** naturally encodes provider-beneficiary-doctor-lab-pharmacy relationships
- **QUBO formulation** via super-node encoding proven effective (Negre et al., 2020)

---

## 📊 Key Metrics Summary

| Category | Metric | Target |
|----------|--------|--------|
| **Model** | PR-AUC | > 0.35 |
| **Model** | Recall @ 30% Precision | > 60% |
| **Operational** | Audit Hit-Rate | > 40% |
| **Business** | Leakage Reduction | > 20% |
| **Quantum** | Gap vs Gurobi/OR-Tools | < 5% |
| **Quantum** | Time-to-Solution (N=1000) | < 60s |

---

## 🛠️ Technology Stack

### Classical Components
- **ML Framework**: scikit-learn, XGBoost, LightGBM
- **Graph Processing**: NetworkX, igraph
- **Data Pipeline**: Apache Spark, pandas
- **API**: FastAPI, uvicorn
- **Explainability**: SHAP, LIME

### Quantum Components
- **SDK**: D-Wave Ocean (dimod, dwave-system)
- **Solvers**: LeapHybridCQMSampler, LeapHybridBQMSampler
- **Fallback**: SimulatedAnnealingSampler, TabuSampler

### Infrastructure
- **Compute**: AWS EC2 / Azure VMs
- **Quantum Access**: D-Wave Leap (cloud)
- **Storage**: PostgreSQL, S3/Blob
- **Orchestration**: Kubernetes, Airflow

---

## 📚 References

### Academic
1. Negre, C.F.A. et al. (2020). "Detecting multiple communities using quantum annealing on the D-Wave system." PLOS ONE.
2. Glover, F. et al. (2019). "Quantum Bridge Analytics I: A Tutorial on Formulating and Using QUBO Models."
3. AWS (2023). "Community Detection using Hybrid Quantum Annealing on Amazon Braket."

### Open Source Inspirations
1. [Healthcare Provider Fraud Detection Analysis](https://github.com/rohansoni634/Healthcare-Provider-Fraud-Detection-Analysis)
2. [D-Wave dimod](https://github.com/dwavesystems/dimod)
3. [AWS Braket Community Detection](https://github.com/aws-samples/amazon-braket-community-detection)

---

## 👥 Stakeholders

| Role | Responsibility |
|------|----------------|
| NHA/SHA | Data partnership, pilot deployment |
| QGAI Engineering | System development |
| QGAI Research | QUBO formulation, benchmarking |
| Compliance Team | Evidence package validation |
| Investigators | End-user feedback |

---

## 📝 Document Control

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | Jan 2026 | QGAI | Initial PRD |
| 2.0 | Jan 2026 | QGAI | Production-ready with QUBO formulations |
| 2.1 | Jan 2026 | QGAI | MVP Implementation Complete |

---

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone <repository-url>
cd RiskProfiling(QFM)

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# (Optional) Set D-Wave API token for quantum solvers
echo "DWAVE_API_TOKEN=your-token" > .env
```

### Run Demo

```bash
# Basic demo with classical solvers
python run_demo.py

# With more providers
python run_demo.py --providers 500

# With D-Wave quantum solver
python run_demo.py --quantum
```

### Start API Server

```bash
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# API Documentation: http://localhost:8000/docs
```

### Run Tests

```bash
pytest tests/ -v
```

---

## 📁 Project Structure

```
RiskProfiling(QFM)/
├── src/
│   ├── config/         # Configuration management
│   ├── data/           # Data schemas & synthetic generator
│   ├── models/         # ML models (fraud, provider risk)
│   ├── quantum/        # QUBO optimization (D-Wave)
│   ├── api/            # FastAPI REST endpoints
│   └── evaluation/     # Metrics & system evaluator
├── tests/              # Test suite
├── docs/               # Phase documentation
├── run_demo.py         # MVP demonstration script
└── requirements.txt    # Python dependencies
```

---

## 📊 MVP Implementation Status

| Phase | Description | Status |
|-------|-------------|--------|
| Phase 1 | Project Setup & Infrastructure | COMPLETE |
| Phase 2 | Classical ML Pipeline | COMPLETE |
| Phase 3 | Quantum Optimization (QUBO) | COMPLETE |
| Phase 4 | FastAPI REST API | COMPLETE |
| Phase 5 | Evaluation & Testing | COMPLETE |

---

*This document is confidential and proprietary to Quantum Gandiva AI.*
