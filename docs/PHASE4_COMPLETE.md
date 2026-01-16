# Phase 4: API Layer (FastAPI Endpoints)

## Status: COMPLETE

---

## Overview

Phase 4 implements the REST API layer using FastAPI, providing endpoints for:
1. **Claim Scoring API** - Real-time fraud probability scoring
2. **Provider Risk API** - Multi-component provider risk assessment
3. **Audit Optimization API** - QUBO-based optimal audit selection
4. **Ring Discovery API** - Collusion ring detection
5. **Benchmarking API** - Quantum vs classical solver comparison
6. **Health & Status** - System health monitoring

---

## Deliverables Checklist

| Deliverable | Status | File(s) |
|-------------|--------|---------|
| API Schemas (Pydantic) | COMPLETE | `src/api/schemas.py` |
| API Routes | COMPLETE | `src/api/routes.py` |
| Service Dependencies | COMPLETE | `src/api/dependencies.py` |
| FastAPI Application | COMPLETE | `src/api/main.py` |
| Module Exports | COMPLETE | `src/api/__init__.py` |

---

## Files Created

```
src/api/
├── __init__.py          # Module exports
├── schemas.py           # Pydantic request/response models (~350 lines)
├── routes.py            # FastAPI endpoints (~500 lines)
├── dependencies.py      # Service dependency injection (~150 lines)
└── main.py              # Application entry point (~150 lines)
```

---

## API Endpoints

### 1. Health & Status

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health` | GET | Full health check with D-Wave status |
| `/api/v1/ready` | GET | Kubernetes readiness probe |
| `/api/v1/live` | GET | Kubernetes liveness probe |

**Example Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z",
  "quantum_available": true,
  "services": [
    {"name": "fraud_model", "status": "healthy"},
    {"name": "audit_selector", "status": "healthy"},
    {"name": "quantum", "status": "available"}
  ]
}
```

---

### 2. Claim Scoring API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/claims/score` | POST | Score batch of claims |

**Request:**
```json
{
  "claims": [
    {
      "claim_id": "CLM-2024-001",
      "provider_id": "HOSP-MH-12345",
      "beneficiary_id": "BEN-2024-001",
      "procedure_code": "CABG",
      "diagnosis_code": "I25.1",
      "claim_amount": 150000,
      "admission_date": "2024-01-10",
      "discharge_date": "2024-01-15",
      "state_code": "MH",
      "district_code": "MUM"
    }
  ],
  "include_explanations": true,
  "include_evidence_card": true
}
```

**Response:**
```json
{
  "request_id": "uuid-here",
  "num_claims": 1,
  "processing_time_ms": 45.2,
  "results": [
    {
      "claim_id": "CLM-2024-001",
      "fraud_probability": 0.72,
      "risk_tier": "high",
      "routing_decision": "enhanced_review",
      "top_risk_factors": [
        {"feature": "amount_zscore", "contribution": 0.25},
        {"feature": "provider_rejection_rate", "contribution": 0.18}
      ]
    }
  ],
  "summary": {"critical": 0, "high": 1, "medium": 0, "low": 0}
}
```

**PRD Reference:** Section 05.2 - Claim Scoring Endpoint

---

### 3. Provider Risk API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/providers/risk` | POST | Score providers for risk |

**Request:**
```json
{
  "providers": [
    {
      "provider_id": "HOSP-MH-12345",
      "provider_name": "City General Hospital",
      "state_code": "MH",
      "district_code": "MUM"
    }
  ],
  "claims_data": [...],
  "include_peer_comparison": true,
  "lookback_days": 365
}
```

**Response:**
```json
{
  "request_id": "uuid-here",
  "num_providers": 1,
  "processing_time_ms": 120.5,
  "results": [
    {
      "provider_id": "HOSP-MH-12345",
      "risk_score_composite": 0.68,
      "risk_tier": "high",
      "component_scores": {
        "volume": 0.45,
        "amount": 0.72,
        "pattern": 0.85,
        "network": 0.60
      },
      "peer_percentile": 92.5,
      "anomaly_flags": ["HIGH_CLAIM_VOLUME", "AMOUNT_OUTLIER"],
      "expected_fraud_recovery": 2500000
    }
  ]
}
```

**PRD Reference:** Section 05.3 - Provider Risk Endpoint

---

### 4. Audit Optimization API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/audit/optimize` | POST | QUBO audit selection |

**Request:**
```json
{
  "provider_scores": [
    {
      "provider_id": "HOSP-MH-12345",
      "risk_score_composite": 0.85,
      "expected_recovery": 3500000
    }
  ],
  "budget": 5000000,
  "capacity": 50,
  "solver": "auto",
  "time_limit_seconds": 60
}
```

**Response:**
```json
{
  "request_id": "uuid-here",
  "solver_used": "dwave_cqm",
  "solve_time_seconds": 23.5,
  "is_feasible": true,
  "objective_value": 45234567,
  "num_selected": 35,
  "total_audit_cost": 4750000,
  "budget_utilization": 0.95,
  "capacity_utilization": 0.70,
  "selected_providers": [
    {
      "provider_id": "HOSP-MH-12345",
      "risk_score": 0.85,
      "expected_recovery": 3500000,
      "audit_cost": 150000
    }
  ],
  "quantum_metrics": {
    "qpu_access_time_ms": 15.2,
    "num_reads": 1000
  }
}
```

**PRD Reference:** Section 05.4 - Audit Optimization Endpoint

---

### 5. Ring Discovery API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/ring/discover` | POST | QUBO ring detection |

**Request:**
```json
{
  "trigger_provider_id": "HOSP-MH-12345",
  "claims_data": [...],
  "subgraph_depth": 2,
  "num_communities": 4,
  "solver": "auto",
  "time_limit_seconds": 60
}
```

**Response:**
```json
{
  "request_id": "uuid-here",
  "solver_used": "dwave_bqm",
  "solve_time_seconds": 18.3,
  "subgraph_nodes": 125,
  "subgraph_edges": 456,
  "modularity_score": 0.4523,
  "num_communities": 4,
  "rings_detected": [
    {
      "ring_id": 2,
      "members": [
        {
          "entity_id": "HOSP-MH-12345",
          "entity_type": "provider",
          "community_id": 2,
          "degree": 45,
          "connection_strength": 123.5
        }
      ],
      "internal_edges": 89,
      "total_claims": 234,
      "cohesion_score": 0.78,
      "evidence_summary": "Ring of 8 entities with 89 internal connections"
    }
  ],
  "trigger_community_id": 2
}
```

**PRD Reference:** Section 05.5 - Ring Discovery Endpoint

---

### 6. Benchmark API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/benchmark/run` | POST | Run solver benchmarks |

**Request:**
```json
{
  "problem_type": "audit_selection",
  "problem_size": 500,
  "num_runs": 10,
  "solvers": ["dwave_cqm", "ortools"]
}
```

**Response:**
```json
{
  "request_id": "uuid-here",
  "problem_type": "audit_selection",
  "problem_size": 500,
  "num_runs": 10,
  "solver_results": {
    "dwave_cqm": {
      "objective_mean": 45234567,
      "objective_std": 234567,
      "time_mean": 23.5,
      "feasibility_rate": 0.95
    },
    "ortools": {
      "objective_mean": 45500000,
      "objective_std": 0,
      "time_mean": 45.2,
      "feasibility_rate": 1.0
    }
  },
  "comparison_metrics": {
    "optimality_gap_pct": 0.58,
    "speedup_vs_ortools": 1.92
  },
  "prd_criteria_met": {
    "meets_gap_target": true,
    "meets_time_target": true,
    "meets_stability_target": true
  }
}
```

**PRD Reference:** Section 05.6 - Benchmark Endpoint

---

### 7. Batch Processing API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/batch/submit` | POST | Submit batch job |
| `/api/v1/batch/status/{job_id}` | GET | Check job status |

---

## Running the API

### Development Mode
```bash
# From project root
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode
```bash
# With gunicorn
gunicorn src.api.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker
```bash
docker build -t pmjay-risk-engine .
docker run -p 8000:8000 -e DWAVE_API_TOKEN=your-token pmjay-risk-engine
```

---

## API Documentation

Once running, access interactive documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## Middleware & Features

| Feature | Implementation |
|---------|----------------|
| CORS | Configurable origins (dev: all, prod: restricted) |
| Gzip Compression | Responses > 1KB compressed |
| Request Logging | All requests logged with timing |
| Error Handling | Global exception handler with structured errors |
| Request ID | X-Request-ID header support |
| Response Timing | X-Process-Time-Ms header |

---

## Service Dependency Injection

The API uses FastAPI's dependency injection:

```python
from src.api.dependencies import (
    get_claim_service,
    get_audit_selector,
    get_ring_discoverer
)

@router.post("/claims/score")
async def score_claims(
    request: ClaimScoringRequest,
    service: ClaimScoringService = Depends(get_claim_service)
):
    ...
```

**ServiceContainer** provides:
- Singleton pattern for expensive resources
- Lazy initialization of models
- D-Wave availability checking
- Health check aggregation

---

## Rate Limits (PRD Section 07.9)

| Endpoint | Limit |
|----------|-------|
| `/claims/score` | 100 req/sec |
| `/claims/score` (batch) | 10 req/sec |
| `/providers/risk` | 50 req/sec |
| `/audit/optimize` | 5 req/min |
| `/ring/discover` | 5 req/min |

---

## Error Response Format

```json
{
  "error": "Validation Error",
  "detail": "claim_amount must be greater than 0",
  "request_id": "uuid-here",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

HTTP Status Codes:
- `200` - Success
- `400` - Bad Request (validation error)
- `404` - Not Found
- `429` - Rate Limited
- `500` - Internal Server Error
- `503` - Service Unavailable (D-Wave offline)

---

## PRD Alignment

| PRD Requirement | Implementation |
|-----------------|----------------|
| RESTful JSON API (05.1) | FastAPI with Pydantic schemas |
| Claim scoring endpoint (05.2) | `/api/v1/claims/score` |
| Provider risk endpoint (05.3) | `/api/v1/providers/risk` |
| Audit optimization (05.4) | `/api/v1/audit/optimize` |
| Ring discovery (05.5) | `/api/v1/ring/discover` |
| Health check (05.7) | `/api/v1/health` |
| Batch processing (05.8) | `/api/v1/batch/*` |

---

## Configuration

Environment variables (`.env`):
```
ENVIRONMENT=development
DEBUG=true
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4
DWAVE_API_TOKEN=your-token
FRAUD_MODEL_PATH=models/claim_fraud_model.pkl
```

---

## Next Steps (Phase 5)

Phase 5 will implement:
1. Complete evaluation framework
2. End-to-end integration tests
3. Performance benchmarking suite
4. Documentation finalization
5. Deployment scripts

---

*Phase 4 Complete - Ready for Phase 5 approval*
