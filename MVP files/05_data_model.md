# 05. Data Model

## Data Schemas, Pipelines, and Storage Architecture

---

## 5.1 Data Sources Overview

Based on the PRD requirements, the system ingests data from NHA/SHA systems:

### 5.1.1 Primary Data Sources

| Source | Description | Volume | Frequency |
|--------|-------------|--------|-----------|
| **Claims Stream** | Pre-auth + claims + ICD/procedure codes + amounts | ~1-2M claims/day | Daily batch |
| **Provider Metadata** | Location, specialty, capacity, history | ~30,000 records | Weekly refresh |
| **Beneficiary History** | De-identified features, treatment patterns | ~55 Cr records | Monthly refresh |
| **Audit Outcomes** | Historical audit results with fraud labels | ~10,000 cases/year | As available |

---

## 5.2 Core Data Schemas

### 5.2.1 Claims Table

```sql
CREATE TABLE claims (
    -- Identifiers
    claim_id            VARCHAR(50) PRIMARY KEY,
    preauth_id          VARCHAR(50),
    provider_id         VARCHAR(50) NOT NULL,
    beneficiary_id      VARCHAR(50) NOT NULL,  -- De-identified
    
    -- Clinical Details
    icd_primary         VARCHAR(10),
    icd_secondary       VARCHAR(10)[],
    procedure_code      VARCHAR(20) NOT NULL,
    package_code        VARCHAR(20),
    package_name        VARCHAR(200),
    
    -- Financial
    claim_amount        DECIMAL(12, 2) NOT NULL,
    approved_amount     DECIMAL(12, 2),
    deduction_amount    DECIMAL(12, 2),
    
    -- Timestamps
    admission_date      DATE,
    discharge_date      DATE,
    claim_submission_ts TIMESTAMP NOT NULL,
    preauth_approval_ts TIMESTAMP,
    
    -- Status
    claim_status        VARCHAR(20),  -- PENDING, APPROVED, REJECTED, UNDER_REVIEW
    
    -- Provider Details (denormalized for performance)
    attending_physician VARCHAR(50),
    operating_physician VARCHAR(50),
    
    -- Audit Trail
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    INDEX idx_provider (provider_id),
    INDEX idx_beneficiary (beneficiary_id),
    INDEX idx_submission_date (claim_submission_ts),
    INDEX idx_procedure (procedure_code)
);
```

### 5.2.2 Provider Table

```sql
CREATE TABLE providers (
    provider_id         VARCHAR(50) PRIMARY KEY,
    provider_name       VARCHAR(200) NOT NULL,
    
    -- Classification
    provider_type       VARCHAR(50),  -- PUBLIC, PRIVATE, TRUST
    ownership_type      VARCHAR(50),
    specialty_primary   VARCHAR(100),
    specialties         VARCHAR(100)[],
    
    -- Location
    state_code          VARCHAR(10) NOT NULL,
    district_code       VARCHAR(10),
    city_tier           VARCHAR(10),  -- TIER1, TIER2, TIER3, TIER4
    region_id           VARCHAR(20),
    
    -- Capacity
    bed_count           INTEGER,
    empanelment_date    DATE,
    accreditation_status VARCHAR(20),
    
    -- Risk Tracking (computed)
    current_risk_score  DECIMAL(5, 4),
    risk_score_30d      DECIMAL(5, 4),
    risk_score_90d      DECIMAL(5, 4),
    last_audit_date     DATE,
    audit_outcome       VARCHAR(20),
    
    -- Metadata
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_state (state_code),
    INDEX idx_region (region_id),
    INDEX idx_risk (current_risk_score DESC)
);
```

### 5.2.3 Beneficiary Features Table

```sql
CREATE TABLE beneficiary_features (
    beneficiary_id      VARCHAR(50) PRIMARY KEY,  -- De-identified hash
    
    -- Demographics (aggregated, not PII)
    age_bucket          VARCHAR(20),  -- 0-18, 19-35, 36-50, 51-65, 65+
    gender              CHAR(1),
    state_code          VARCHAR(10),
    
    -- Utilization Patterns
    total_claims_12m    INTEGER,
    total_amount_12m    DECIMAL(12, 2),
    unique_providers_12m INTEGER,
    unique_procedures_12m INTEGER,
    
    -- Anomaly Indicators
    anomaly_score       DECIMAL(5, 4),
    repeat_admission_flag BOOLEAN,
    multi_provider_flag BOOLEAN,
    
    -- Timestamps
    first_claim_date    DATE,
    last_claim_date     DATE,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_anomaly (anomaly_score DESC)
);
```

### 5.2.4 Audit Outcomes Table

```sql
CREATE TABLE audit_outcomes (
    audit_id            VARCHAR(50) PRIMARY KEY,
    provider_id         VARCHAR(50) NOT NULL,
    
    -- Audit Details
    audit_type          VARCHAR(50),  -- ROUTINE, TRIGGERED, RANDOM
    audit_start_date    DATE NOT NULL,
    audit_end_date      DATE,
    
    -- Findings
    outcome             VARCHAR(20) NOT NULL,  -- FRAUD_CONFIRMED, PARTIAL_FRAUD, CLEARED, INCONCLUSIVE
    fraud_amount        DECIMAL(12, 2),
    recovery_amount     DECIMAL(12, 2),
    
    -- Claims Reviewed
    claims_reviewed     INTEGER,
    claims_fraudulent   INTEGER,
    fraud_types         VARCHAR(50)[],  -- PHANTOM, UPCODING, UNBUNDLING, etc.
    
    -- Evidence
    evidence_summary    TEXT,
    
    -- Timestamps
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (provider_id) REFERENCES providers(provider_id),
    INDEX idx_provider_audit (provider_id),
    INDEX idx_outcome (outcome)
);
```

---

## 5.3 Feature Store Schema

### 5.3.1 Claim-Level Features

```sql
CREATE TABLE claim_features (
    claim_id            VARCHAR(50) PRIMARY KEY,
    
    -- Temporal Features
    hour_of_day         INTEGER,
    day_of_week         INTEGER,
    is_weekend          BOOLEAN,
    days_since_last_claim INTEGER,
    claims_same_day     INTEGER,
    claims_last_7d      INTEGER,
    claims_last_30d     INTEGER,
    
    -- Amount Features
    amount_zscore_provider DECIMAL(8, 4),
    amount_zscore_procedure DECIMAL(8, 4),
    amount_percentile   DECIMAL(5, 4),
    
    -- Clinical Features
    los_days            INTEGER,  -- Length of Stay
    los_zscore          DECIMAL(8, 4),
    procedure_rarity_score DECIMAL(5, 4),
    diagnosis_procedure_match DECIMAL(5, 4),
    
    -- Provider Context
    provider_claim_velocity DECIMAL(8, 4),
    provider_amount_trend DECIMAL(8, 4),
    
    -- Network Features
    beneficiary_provider_edge_count INTEGER,
    shared_beneficiary_count INTEGER,
    
    -- Computed
    feature_vector      FLOAT[],  -- 150-dimensional vector
    
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (claim_id) REFERENCES claims(claim_id)
);
```

### 5.3.2 Provider-Level Features

```sql
CREATE TABLE provider_features (
    provider_id         VARCHAR(50),
    feature_date        DATE,
    
    PRIMARY KEY (provider_id, feature_date),
    
    -- Volume Metrics (30-day window)
    claim_count_30d     INTEGER,
    total_amount_30d    DECIMAL(14, 2),
    unique_beneficiaries_30d INTEGER,
    unique_procedures_30d INTEGER,
    
    -- Drift Metrics
    claim_count_change_pct DECIMAL(8, 4),
    amount_change_pct   DECIMAL(8, 4),
    procedure_mix_drift DECIMAL(8, 4),
    
    -- Peer Comparison
    claim_zscore_vs_peers DECIMAL(8, 4),
    amount_zscore_vs_peers DECIMAL(8, 4),
    
    -- Risk Signals
    rejection_rate_30d  DECIMAL(5, 4),
    manual_review_rate  DECIMAL(5, 4),
    
    -- Graph Metrics
    degree_centrality   DECIMAL(8, 6),
    clustering_coefficient DECIMAL(8, 6),
    pagerank_score      DECIMAL(8, 6),
    
    FOREIGN KEY (provider_id) REFERENCES providers(provider_id)
);
```

---

## 5.4 Risk Score Tables

### 5.4.1 Claim Risk Scores

```sql
CREATE TABLE claim_risk_scores (
    claim_id            VARCHAR(50) PRIMARY KEY,
    
    -- Model Output
    fraud_probability   DECIMAL(5, 4) NOT NULL,
    model_version       VARCHAR(20) NOT NULL,
    
    -- Routing Decision
    routing_decision    VARCHAR(20),  -- AUTO_APPROVE, MANUAL_REVIEW, DENY
    confidence_level    VARCHAR(10),  -- HIGH, MEDIUM, LOW
    
    -- Explainability
    top_features        JSONB,  -- [{feature, value, contribution}, ...]
    reason_codes        VARCHAR(20)[],
    
    -- Timestamps
    scored_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (claim_id) REFERENCES claims(claim_id),
    INDEX idx_fraud_prob (fraud_probability DESC),
    INDEX idx_routing (routing_decision)
);
```

### 5.4.2 Provider Risk Scores

```sql
CREATE TABLE provider_risk_scores (
    provider_id         VARCHAR(50),
    score_date          DATE,
    
    PRIMARY KEY (provider_id, score_date),
    
    -- Risk Scores
    risk_score_composite DECIMAL(5, 4) NOT NULL,
    risk_score_volume   DECIMAL(5, 4),
    risk_score_amount   DECIMAL(5, 4),
    risk_score_pattern  DECIMAL(5, 4),
    risk_score_network  DECIMAL(5, 4),
    
    -- Classification
    risk_tier           VARCHAR(10),  -- HIGH, MEDIUM, LOW
    
    -- Model Info
    model_version       VARCHAR(20),
    
    -- Audit Recommendation
    audit_priority      INTEGER,  -- 1 = highest
    expected_recovery   DECIMAL(12, 2),
    audit_cost_estimate DECIMAL(10, 2),
    
    FOREIGN KEY (provider_id) REFERENCES providers(provider_id),
    INDEX idx_risk_tier (risk_tier),
    INDEX idx_audit_priority (audit_priority)
);
```

---

## 5.5 Optimization Tables

### 5.5.1 Audit Selection Results

```sql
CREATE TABLE audit_selection_results (
    selection_id        VARCHAR(50) PRIMARY KEY,
    selection_date      DATE NOT NULL,
    
    -- Problem Parameters
    total_budget        DECIMAL(12, 2),
    total_capacity      INTEGER,
    num_candidates      INTEGER,
    
    -- Solution
    selected_providers  VARCHAR(50)[],
    num_selected        INTEGER,
    total_expected_recovery DECIMAL(14, 2),
    total_audit_cost    DECIMAL(12, 2),
    
    -- Solver Info
    solver_used         VARCHAR(20),  -- DWAVE_CQM, GUROBI, ORTOOLS
    solve_time_seconds  DECIMAL(8, 3),
    objective_value     DECIMAL(14, 2),
    is_feasible         BOOLEAN,
    
    -- Constraints Satisfied
    budget_utilization  DECIMAL(5, 4),
    coverage_by_region  JSONB,
    
    -- Metadata
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 5.5.2 Ring Discovery Results

```sql
CREATE TABLE ring_discovery_results (
    discovery_id        VARCHAR(50) PRIMARY KEY,
    trigger_provider_id VARCHAR(50),
    discovery_date      TIMESTAMP NOT NULL,
    
    -- Graph Info
    graph_nodes         INTEGER,
    graph_edges         INTEGER,
    
    -- Solution
    num_communities     INTEGER,
    ring_nodes          VARCHAR(50)[],
    ring_score          DECIMAL(8, 6),
    modularity_score    DECIMAL(8, 6),
    
    -- Solver Info
    solver_used         VARCHAR(20),  -- DWAVE_BQM, LOUVAIN, LEIDEN
    solve_time_seconds  DECIMAL(8, 3),
    
    -- Evidence
    evidence_summary    TEXT,
    entity_types        JSONB,  -- {providers: [...], beneficiaries: [...], ...}
    
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (trigger_provider_id) REFERENCES providers(provider_id)
);
```

---

## 5.6 Data Pipeline Architecture

### 5.6.1 Daily Batch Pipeline

```python
# Airflow DAG Definition
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'qgai',
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'pmjay_daily_pipeline',
    default_args=default_args,
    schedule_interval='0 1 * * *',  # 1 AM daily
    start_date=datetime(2026, 1, 1),
    catchup=False,
) as dag:
    
    # Task 1: Ingest Claims
    ingest_claims = PythonOperator(
        task_id='ingest_claims',
        python_callable=ingest_claims_from_nha,
        op_kwargs={'date': '{{ ds }}'}
    )
    
    # Task 2: Feature Engineering
    compute_features = PythonOperator(
        task_id='compute_features',
        python_callable=compute_claim_features,
        op_kwargs={'date': '{{ ds }}'}
    )
    
    # Task 3: Model Inference
    score_claims = PythonOperator(
        task_id='score_claims',
        python_callable=run_fraud_model_inference,
        op_kwargs={'date': '{{ ds }}'}
    )
    
    # Task 4: Update Provider Scores
    update_provider_scores = PythonOperator(
        task_id='update_provider_scores',
        python_callable=compute_provider_risk_scores,
        op_kwargs={'date': '{{ ds }}'}
    )
    
    # Task 5: Generate Alerts
    generate_alerts = PythonOperator(
        task_id='generate_alerts',
        python_callable=generate_high_risk_alerts,
        op_kwargs={'date': '{{ ds }}'}
    )
    
    # Dependencies
    ingest_claims >> compute_features >> score_claims >> update_provider_scores >> generate_alerts
```

### 5.6.2 Weekly Optimization Pipeline

```python
with DAG(
    'pmjay_weekly_optimization',
    default_args=default_args,
    schedule_interval='0 2 * * 1',  # 2 AM Monday
    start_date=datetime(2026, 1, 1),
    catchup=False,
) as dag:
    
    # Task 1: Aggregate Risk Scores
    aggregate_scores = PythonOperator(
        task_id='aggregate_scores',
        python_callable=aggregate_provider_scores_for_optimization
    )
    
    # Task 2: Build QUBO Problem
    build_qubo = PythonOperator(
        task_id='build_qubo',
        python_callable=build_audit_selection_cqm
    )
    
    # Task 3: Solve (D-Wave)
    solve_dwave = PythonOperator(
        task_id='solve_dwave',
        python_callable=solve_with_dwave_hybrid,
        op_kwargs={'time_limit': 60}
    )
    
    # Task 4: Validate Solution
    validate_solution = PythonOperator(
        task_id='validate_solution',
        python_callable=validate_and_store_audit_selection
    )
    
    # Task 5: Generate Audit Assignments
    generate_assignments = PythonOperator(
        task_id='generate_assignments',
        python_callable=create_investigator_assignments
    )
    
    aggregate_scores >> build_qubo >> solve_dwave >> validate_solution >> generate_assignments
```

---

## 5.7 Data Quality Rules

### 5.7.1 Validation Rules

```python
DATA_QUALITY_RULES = {
    "claims": {
        "claim_id": {"type": "string", "required": True, "unique": True},
        "provider_id": {"type": "string", "required": True, "exists_in": "providers"},
        "claim_amount": {"type": "decimal", "min": 0, "max": 10000000},
        "procedure_code": {"type": "string", "required": True, "pattern": r"^[A-Z0-9]+$"},
        "admission_date": {"type": "date", "max": "today"},
        "discharge_date": {"type": "date", "gte_field": "admission_date"},
    },
    "providers": {
        "provider_id": {"type": "string", "required": True, "unique": True},
        "state_code": {"type": "string", "required": True, "in_list": VALID_STATE_CODES},
        "bed_count": {"type": "integer", "min": 1, "max": 10000},
    }
}

def validate_claims_batch(claims_df):
    """
    Validate a batch of claims against quality rules.
    """
    errors = []
    
    for rule_name, rule in DATA_QUALITY_RULES["claims"].items():
        if rule.get("required") and claims_df[rule_name].isna().any():
            errors.append(f"Missing required field: {rule_name}")
        
        if rule.get("type") == "decimal":
            invalid = claims_df[
                (claims_df[rule_name] < rule.get("min", float('-inf'))) |
                (claims_df[rule_name] > rule.get("max", float('inf')))
            ]
            if len(invalid) > 0:
                errors.append(f"Out of range values in {rule_name}: {len(invalid)} rows")
    
    return errors
```

---

## 5.8 Data Retention Policy

| Data Type | Retention Period | Archive Strategy |
|-----------|------------------|------------------|
| Raw Claims | 3 years | Cold storage after 1 year |
| Features | 2 years | Recomputable from raw |
| Risk Scores | 3 years | Required for audit trails |
| Audit Outcomes | 7 years | Compliance requirement |
| Optimization Results | 2 years | Historical analysis |

---

*Next: [06_classical_ml_pipeline.md](./06_classical_ml_pipeline.md)*
