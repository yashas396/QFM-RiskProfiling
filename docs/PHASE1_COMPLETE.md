# Phase 1: Project Setup & Core Infrastructure

## Status: COMPLETE

---

## Overview

Phase 1 establishes the foundational project structure, configuration system, data schemas, and synthetic data generation capability for the PM-JAY Risk Profiling Engine.

---

## Deliverables Checklist

| Deliverable | Status | File(s) |
|-------------|--------|---------|
| Project Directory Structure | COMPLETE | See structure below |
| Python Dependencies | COMPLETE | `requirements.txt` |
| Configuration System | COMPLETE | `src/config/settings.py` |
| Data Schemas (Pydantic) | COMPLETE | `src/data/schemas.py` |
| Synthetic Data Generator | COMPLETE | `src/data/synthetic_data.py` |
| Environment Template | COMPLETE | `.env.example` |

---

## Project Structure Created

```
RiskProfiling(QFM)/
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment template
├── docs/
│   └── PHASE1_COMPLETE.md       # This documentation
├── data/
│   ├── raw/                     # Raw data storage
│   ├── processed/               # Processed data
│   └── synthetic/               # Synthetic test data
├── models/                       # Trained model storage
├── notebooks/                    # Jupyter notebooks
├── tests/
│   └── __init__.py
└── src/
    ├── __init__.py
    ├── config/
    │   ├── __init__.py
    │   └── settings.py          # Configuration classes
    ├── data/
    │   ├── __init__.py
    │   ├── schemas.py           # Pydantic data models
    │   └── synthetic_data.py    # Data generator
    ├── models/
    │   └── __init__.py          # (Phase 3)
    ├── quantum/
    │   └── __init__.py          # (Phase 4)
    ├── api/
    │   └── __init__.py          # (Phase 5)
    ├── evaluation/
    │   └── __init__.py          # (Phase 6)
    └── utils/
        └── __init__.py
```

---

## Key Components

### 1. Configuration System (`src/config/settings.py`)

Comprehensive configuration using Pydantic:

- **EnvironmentSettings**: Database, D-Wave API, API server settings
- **FraudModelConfig**: XGBoost model hyperparameters
- **ProviderRiskConfig**: Provider risk scoring weights
- **QUBOAuditSelectionConfig**: Audit selection QUBO parameters
- **QUBORingDiscoveryConfig**: Ring discovery QUBO parameters
- **FeatureConfig**: 150+ features categorized by type
- **RoutingConfig**: Claim routing decision thresholds
- **RateLimitConfig**: API rate limits

**PRD Reference**: Section 03 (Solution Architecture), Section 06 (ML Pipeline)

### 2. Data Schemas (`src/data/schemas.py`)

Pydantic models for all data entities:

| Model | Description | PRD Reference |
|-------|-------------|---------------|
| `Claim` | Claims data with validation | Section 05.2.1 |
| `Provider` | Hospital/provider data | Section 05.2.2 |
| `BeneficiaryFeatures` | De-identified patient features | Section 05.2.3 |
| `AuditOutcome` | Audit results and findings | Section 05.2.4 |
| `ClaimRiskScore` | Fraud prediction output | Section 05.4.1 |
| `ProviderRiskScore` | Provider risk scoring output | Section 05.4.2 |
| `AuditSelectionResult` | QUBO optimization result | Section 05.5.1 |
| `RingDiscoveryResult` | Ring detection result | Section 05.5.2 |

**Enums defined**:
- `ClaimStatus`: PENDING, APPROVED, REJECTED, UNDER_REVIEW
- `RiskTier`: HIGH, MEDIUM, LOW
- `RoutingDecision`: AUTO_APPROVE, MANUAL_REVIEW, DENY
- `AuditOutcomeType`: FRAUD_CONFIRMED, PARTIAL_FRAUD, CLEARED, INCONCLUSIVE
- `FraudType`: PHANTOM, UPCODING, UNBUNDLING, etc.

### 3. Synthetic Data Generator (`src/data/synthetic_data.py`)

Generates realistic PM-JAY-like data for development:

**Capabilities**:
- Generate N providers across 36 Indian states
- Generate de-identified beneficiary features
- Generate claims with configurable fraud rate (~3% default)
- Generate audit outcomes with realistic distributions
- Inject realistic fraud patterns (phantom, upcoding, etc.)

**Usage**:
```python
from src.data import SyntheticDataGenerator

generator = SyntheticDataGenerator(seed=42)
dataset = generator.generate_complete_dataset(
    num_providers=1000,
    num_beneficiaries=5000,
    num_claims=50000,
    num_audits=500,
    fraud_rate=0.03
)
generator.save_dataset(dataset, "data/synthetic")
```

**CLI Usage**:
```bash
python -m src.data.synthetic_data \
    --providers 1000 \
    --claims 50000 \
    --fraud-rate 0.03 \
    --output data/synthetic
```

**PRD Reference**: Section 10.2 (R2: NHA Data Access Delays Mitigation)

---

## Dependencies Installed

### Core
- numpy, pandas, scipy

### Machine Learning
- scikit-learn, xgboost, lightgbm, shap, imbalanced-learn

### Graph Processing
- networkx, python-louvain, igraph, leidenalg

### Quantum Computing (D-Wave Ocean SDK)
- dwave-ocean-sdk, dimod, dwave-system, dwave-neal

### Classical Optimization
- ortools

### API Framework
- fastapi, uvicorn, pydantic

### Database
- sqlalchemy, psycopg2-binary, alembic

---

## How to Use

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env with your settings
```

### 2. Generate Synthetic Data

```python
from src.data import SyntheticDataGenerator

generator = SyntheticDataGenerator(seed=42)
dataset = generator.generate_complete_dataset()

# Access DataFrames
providers_df = dataset["providers"]
claims_df = dataset["claims"]
labels_df = dataset["labels"]

print(f"Generated {len(claims_df)} claims")
print(f"Fraud rate: {labels_df['is_fraudulent'].mean():.2%}")
```

### 3. Load Configuration

```python
from src.config import (
    settings,
    fraud_model_config,
    qubo_audit_config
)

print(f"Environment: {settings.ENVIRONMENT}")
print(f"Target PR-AUC: {fraud_model_config.target_pr_auc}")
print(f"QUBO Time Limit: {qubo_audit_config.time_limit}s")
```

---

## Next Steps (Phase 2)

Phase 2 will implement:
1. Feature engineering pipeline (150 features)
2. Claim fraud detection model (XGBoost)
3. Provider risk scoring model (LightGBM)
4. Model inference service
5. SHAP explainability

---

## PRD Alignment

| PRD Requirement | Implementation |
|-----------------|----------------|
| Data schemas (Section 05) | `src/data/schemas.py` |
| Feature categories (Section 06.2.2) | `FeatureConfig` in settings |
| Synthetic data for development (Section 10) | `SyntheticDataGenerator` |
| Configuration management | `src/config/settings.py` |

---

## Quality Checklist

- [x] All data models have validation
- [x] Configuration uses environment variables
- [x] Synthetic data matches PM-JAY distributions
- [x] Fraud patterns injected realistically
- [x] Documentation complete
- [x] Type hints throughout

---

*Phase 1 Complete - Ready for Phase 2 approval*
