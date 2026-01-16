# 03. Solution Architecture

## Hybrid Quantum-Classical System Design

---

## 3.1 Architecture Overview

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                        PM-JAY Risk Profiling Engine                              │
├──────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                           DATA LAYER                                         ││
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    ││
│  │  │   Claims     │  │  Providers   │  │ Beneficiaries│  │    Audit     │    ││
│  │  │   Stream     │  │  Metadata    │  │   History    │  │   Outcomes   │    ││
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘    ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                      │                                           │
│                                      ▼                                           │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                      FEATURE ENGINEERING LAYER                               ││
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    ││
│  │  │   Temporal   │  │   Clinical   │  │    Graph     │  │   Provider   │    ││
│  │  │   Features   │  │  Plausibility│  │   Features   │  │    Drift     │    ││
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘    ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                      │                                           │
│                    ┌─────────────────┴─────────────────┐                        │
│                    ▼                                   ▼                        │
│  ┌──────────────────────────────┐    ┌──────────────────────────────┐          │
│  │     CLASSICAL ML LAYER       │    │     QUANTUM OPTIMIZATION      │          │
│  │  ┌────────────────────────┐  │    │  ┌────────────────────────┐  │          │
│  │  │  Claim Fraud Model     │  │    │  │  QUBO Audit Selection  │  │          │
│  │  │  (XGBoost/LightGBM)    │  │    │  │  (D-Wave Hybrid)       │  │          │
│  │  └────────────────────────┘  │    │  └────────────────────────┘  │          │
│  │  ┌────────────────────────┐  │    │  ┌────────────────────────┐  │          │
│  │  │  Provider Risk Model   │  │    │  │  QUBO Ring Discovery   │  │          │
│  │  │  (Time-series + Drift) │  │    │  │  (Modularity Max)      │  │          │
│  │  └────────────────────────┘  │    │  └────────────────────────┘  │          │
│  └──────────────────────────────┘    └──────────────────────────────┘          │
│                    │                                   │                        │
│                    └─────────────────┬─────────────────┘                        │
│                                      ▼                                           │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                       EXPLAINABILITY LAYER                                   ││
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐          ││
│  │  │  SHAP Explanations│  │  Reason Codes   │  │  Evidence Cards  │          ││
│  │  └──────────────────┘  └──────────────────┘  └──────────────────┘          ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                      │                                           │
│                                      ▼                                           │
│  ┌─────────────────────────────────────────────────────────────────────────────┐│
│  │                         API / PRESENTATION LAYER                             ││
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    ││
│  │  │  REST API    │  │  Dashboard   │  │  Batch Jobs  │  │   Alerts     │    ││
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘    ││
│  └─────────────────────────────────────────────────────────────────────────────┘│
│                                                                                  │
└──────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3.2 Component Design

### 3.2.1 Data Layer

```python
# Data Sources Schema
data_sources = {
    "claims": {
        "source": "NHA Transaction Management System",
        "format": "CSV/Parquet",
        "frequency": "Daily batch",
        "volume": "~1-2M claims/day peak",
        "retention": "3 years rolling"
    },
    "providers": {
        "source": "NHA Empanelment Database",
        "format": "PostgreSQL",
        "frequency": "Weekly refresh",
        "volume": "~30,000 records"
    },
    "beneficiaries": {
        "source": "NHA Beneficiary Registry",
        "format": "PostgreSQL",
        "frequency": "Monthly refresh",
        "volume": "~55 Cr records (de-identified)"
    },
    "audit_outcomes": {
        "source": "SHA Investigation Systems",
        "format": "CSV/Excel",
        "frequency": "As available",
        "volume": "~10,000 cases/year"
    }
}
```

### 3.2.2 Feature Engineering Layer

| Feature Category | Features | Computation |
|------------------|----------|-------------|
| **Temporal** | Claim burst score, day-of-week patterns, seasonality | Rolling windows |
| **Clinical** | Procedure-diagnosis consistency, rare combo flags | Lookup tables |
| **Graph** | Provider degree, clustering coefficient, PageRank | NetworkX |
| **Drift** | Procedure mix change, claim amount trend | Z-score vs history |

### 3.2.3 Classical ML Layer

```python
# Model Configuration
classical_models = {
    "claim_fraud": {
        "algorithm": "XGBoost",
        "task": "Binary classification",
        "features": 150,
        "training_window": "12 months",
        "retraining": "Monthly"
    },
    "provider_risk": {
        "algorithm": "LightGBM + Time-series",
        "task": "Risk scoring",
        "features": 80,
        "window": "30/90-day rolling",
        "retraining": "Weekly"
    }
}
```

### 3.2.4 Quantum Optimization Layer

```python
# Quantum Module Configuration
quantum_modules = {
    "audit_selection": {
        "formulation": "Constrained Quadratic Model (CQM)",
        "solver": "LeapHybridCQMSampler",
        "fallback": "GurobiMILP",
        "time_limit": 60,  # seconds
        "problem_size": 1000  # max hospitals per run
    },
    "ring_discovery": {
        "formulation": "Binary Quadratic Model (BQM)",
        "solver": "LeapHybridBQMSampler",
        "fallback": "LouvainCommunity",
        "num_communities": "auto",
        "max_nodes": 500
    }
}
```

---

## 3.3 Data Flow

### 3.3.1 Batch Pipeline (Daily)

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Raw Claims │ -> │   Feature   │ -> │   Model     │ -> │   Risk      │
│  Ingestion  │    │  Engineering│    │  Inference  │    │   Scores    │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
      │                  │                  │                  │
      │                  │                  │                  │
    T+0:00            T+1:00            T+2:00            T+2:30
    (midnight)        (1 AM)            (2 AM)          (available)
```

### 3.3.2 Optimization Pipeline (Weekly)

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Aggregate  │ -> │  Build QUBO │ -> │   Solve     │ -> │   Audit     │
│  Risk Scores│    │  Problem    │    │  (D-Wave)   │    │   Targets   │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
      │                  │                  │                  │
      │                  │                  │                  │
    Monday            Monday             Monday            Monday
    T+0:00            T+0:30             T+1:00           T+1:30
```

### 3.3.3 Ring Discovery Pipeline (On-Demand)

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Flag High- │ -> │  Build Local│ -> │   QUBO      │ -> │   Ring      │
│  Risk Cluster│   │  Graph      │    │  Community  │    │   Evidence  │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
      │                  │                  │                  │
   Trigger:           +10 sec           +60 sec            +90 sec
   Provider score > 0.8
```

---

## 3.4 Technology Stack

### 3.4.1 Classical Stack

| Component | Technology | Justification |
|-----------|------------|---------------|
| **ML Training** | scikit-learn, XGBoost, LightGBM | Industry standard, well-maintained |
| **Data Processing** | Apache Spark, pandas | Scalable batch processing |
| **Graph Processing** | NetworkX, igraph | Community detection, centrality |
| **API** | FastAPI | High performance, async support |
| **Storage** | PostgreSQL, S3 | Relational + blob storage |
| **Orchestration** | Apache Airflow | DAG-based workflow management |

### 3.4.2 Quantum Stack

| Component | Technology | Justification |
|-----------|------------|---------------|
| **SDK** | D-Wave Ocean (dimod, dwave-system) | Production-ready, well-documented |
| **Hybrid Solver** | LeapHybridCQMSampler | Handles constraints natively |
| **BQM Solver** | LeapHybridBQMSampler | Optimized for modularity |
| **Fallback** | SimulatedAnnealingSampler | Local testing, backup |
| **Classical Benchmark** | Gurobi, OR-Tools | MILP comparison |

### 3.4.3 Infrastructure

```yaml
# Infrastructure Configuration
infrastructure:
  compute:
    development:
      instance_type: "m5.2xlarge"
      count: 2
    production:
      instance_type: "m5.4xlarge"
      count: 4
      auto_scaling: true
  
  quantum:
    provider: "D-Wave Leap"
    plan: "Professional"
    time_limit_per_job: 120  # seconds
    monthly_budget: "$X"
  
  storage:
    primary_db:
      type: "PostgreSQL"
      size: "500 GB"
    data_lake:
      type: "S3"
      size: "2 TB"
  
  monitoring:
    - "CloudWatch"
    - "Prometheus"
    - "Grafana"
```

---

## 3.5 Security Architecture

### 3.5.1 Data Protection

| Layer | Mechanism |
|-------|-----------|
| **In Transit** | TLS 1.3 |
| **At Rest** | AES-256 encryption |
| **Access Control** | IAM roles, RBAC |
| **Audit Logging** | CloudTrail, application logs |

### 3.5.2 Healthcare Data Compliance

```
┌────────────────────────────────────────────────────────────────┐
│                    DATA ANONYMIZATION PIPELINE                 │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  Raw Data → De-identification → Feature Extraction → Storage   │
│                     │                                          │
│                     ▼                                          │
│            • Remove direct identifiers (name, Aadhaar)         │
│            • Hash quasi-identifiers                            │
│            • Aggregate to provider level for optimization      │
│            • K-anonymity for beneficiary features              │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

---

## 3.6 Failure Handling

### 3.6.1 Quantum Solver Fallback

```python
def solve_audit_selection(problem):
    """
    Solve audit selection with automatic fallback.
    """
    try:
        # Primary: D-Wave Hybrid
        sampler = LeapHybridCQMSampler()
        result = sampler.sample_cqm(problem, time_limit=60)
        
        if result.first.is_feasible:
            return QuantumResult(result, source="dwave")
        else:
            raise InfeasibleSolutionError()
            
    except (DWaveError, TimeoutError, InfeasibleSolutionError):
        # Fallback: Gurobi MILP
        logger.warning("D-Wave failed, falling back to Gurobi")
        result = solve_with_gurobi(problem)
        return ClassicalResult(result, source="gurobi")
```

### 3.6.2 Service Availability

| Component | SLA Target | Fallback |
|-----------|------------|----------|
| Claim Scoring API | 99.9% | Cache + static rules |
| Audit Optimization | 99% | Previous week's targets |
| Ring Discovery | 95% | Louvain algorithm |
| Dashboard | 99.5% | Read-only mode |

---

## 3.7 Scalability Design

### 3.7.1 Horizontal Scaling

```
                    ┌─────────────┐
                    │   Load      │
                    │  Balancer   │
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────▼────┐       ┌────▼────┐       ┌────▼────┐
   │ API Pod │       │ API Pod │       │ API Pod │
   │   #1    │       │   #2    │       │   #3    │
   └────┬────┘       └────┬────┘       └────┬────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                    ┌──────▼──────┐
                    │  Database   │
                    │  (Primary)  │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │  Read       │
                    │  Replicas   │
                    └─────────────┘
```

### 3.7.2 Problem Size Scaling

| Problem Size | Strategy |
|--------------|----------|
| N < 500 | Direct QUBO solve |
| 500 < N < 5000 | Hybrid decomposition |
| N > 5000 | Region-based partitioning + merge |

---

*Next: [04_qubo_formulations.md](./04_qubo_formulations.md)*
