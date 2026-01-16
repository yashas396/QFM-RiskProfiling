# 07. API Specification

## REST API Endpoints and Contracts

---

## 7.1 API Overview

The PM-JAY Risk Profiling Engine exposes RESTful APIs for:
- Real-time claim scoring
- Provider risk queries
- Audit optimization triggers
- Ring discovery requests
- Evidence package retrieval

### Base URL
```
Production: https://api.pmjay-risk.qgai.in/v1
Staging:    https://api-staging.pmjay-risk.qgai.in/v1
```

### Authentication
```
Authorization: Bearer <JWT_TOKEN>
```

---

## 7.2 Claim Scoring API

### 7.2.1 Score Single Claim

**Endpoint:** `POST /claims/score`

**Description:** Real-time fraud scoring for a single claim.

**Request:**
```json
{
  "claim_id": "CLM-2026-001234",
  "provider_id": "HOSP-MH-12345",
  "beneficiary_id": "BEN-HASH-ABC123",
  "procedure_code": "P001234",
  "icd_primary": "J18.9",
  "claim_amount": 45000.00,
  "admission_date": "2026-01-10",
  "discharge_date": "2026-01-12",
  "attending_physician": "DOC-12345"
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "claim_id": "CLM-2026-001234",
    "fraud_probability": 0.72,
    "routing_decision": "MANUAL_REVIEW",
    "confidence": "HIGH",
    "reason_codes": [
      "AMOUNT_ANOMALY",
      "HIGH_CLAIM_FREQUENCY",
      "NETWORK_RISK"
    ],
    "top_risk_factors": [
      {
        "factor": "Unusual Claim Amount",
        "contribution": 0.28,
        "description": "Claim amount is 2.3 standard deviations above provider average"
      },
      {
        "factor": "High Claim Frequency",
        "contribution": 0.21,
        "description": "Provider submitted 3x more claims than usual this week"
      }
    ],
    "model_version": "v2.1.0",
    "scored_at": "2026-01-13T10:30:45Z"
  }
}
```

**Error Response:**
```json
{
  "status": "error",
  "error": {
    "code": "INVALID_PROCEDURE_CODE",
    "message": "Procedure code P999999 not found in package list",
    "details": {
      "field": "procedure_code",
      "value": "P999999"
    }
  }
}
```

### 7.2.2 Batch Score Claims

**Endpoint:** `POST /claims/score/batch`

**Description:** Score multiple claims in a single request.

**Request:**
```json
{
  "claims": [
    { "claim_id": "CLM-001", ... },
    { "claim_id": "CLM-002", ... }
  ],
  "options": {
    "include_explanations": true,
    "parallel": true
  }
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "results": [
      { "claim_id": "CLM-001", "fraud_probability": 0.15, ... },
      { "claim_id": "CLM-002", "fraud_probability": 0.82, ... }
    ],
    "summary": {
      "total_scored": 2,
      "high_risk_count": 1,
      "avg_processing_time_ms": 45
    }
  }
}
```

---

## 7.3 Provider Risk API

### 7.3.1 Get Provider Risk Score

**Endpoint:** `GET /providers/{provider_id}/risk`

**Description:** Retrieve current risk score for a provider.

**Response:**
```json
{
  "status": "success",
  "data": {
    "provider_id": "HOSP-MH-12345",
    "provider_name": "City General Hospital",
    "risk_scores": {
      "composite": 0.68,
      "volume": 0.55,
      "amount": 0.72,
      "pattern": 0.65,
      "network": 0.78
    },
    "risk_tier": "HIGH",
    "audit_priority": 12,
    "trend": {
      "direction": "INCREASING",
      "change_30d": 0.15
    },
    "last_audit": {
      "date": "2025-06-15",
      "outcome": "PARTIAL_FRAUD"
    },
    "score_date": "2026-01-13",
    "model_version": "v1.8.0"
  }
}
```

### 7.3.2 List High-Risk Providers

**Endpoint:** `GET /providers/high-risk`

**Query Parameters:**
- `risk_tier`: Filter by tier (HIGH, MEDIUM)
- `state_code`: Filter by state
- `limit`: Number of results (default: 50, max: 200)
- `offset`: Pagination offset

**Response:**
```json
{
  "status": "success",
  "data": {
    "providers": [
      {
        "provider_id": "HOSP-MH-12345",
        "provider_name": "City General Hospital",
        "risk_score": 0.85,
        "risk_tier": "HIGH",
        "state_code": "MH",
        "expected_recovery": 2500000.00
      }
    ],
    "pagination": {
      "total": 156,
      "limit": 50,
      "offset": 0
    }
  }
}
```

---

## 7.4 Audit Optimization API

### 7.4.1 Trigger Audit Selection

**Endpoint:** `POST /optimization/audit-selection`

**Description:** Run QUBO optimization for audit target selection.

**Request:**
```json
{
  "parameters": {
    "budget": 5000000.00,
    "capacity": 50,
    "regions": {
      "MH": {"min": 5, "max": 15},
      "KA": {"min": 3, "max": 10},
      "TN": {"min": 3, "max": 10}
    }
  },
  "options": {
    "solver": "AUTO",
    "time_limit_seconds": 60,
    "include_benchmark": true
  }
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "selection_id": "SEL-2026-W02",
    "selected_providers": [
      {
        "provider_id": "HOSP-MH-12345",
        "provider_name": "City General Hospital",
        "expected_recovery": 2500000.00,
        "audit_cost": 75000.00,
        "region": "MH"
      }
    ],
    "summary": {
      "num_selected": 42,
      "total_expected_recovery": 45000000.00,
      "total_audit_cost": 3200000.00,
      "budget_utilization": 0.64
    },
    "solver_info": {
      "solver_used": "DWAVE_CQM",
      "solve_time_seconds": 23.4,
      "is_feasible": true,
      "objective_value": 45000000.00
    },
    "benchmark": {
      "gurobi_objective": 45500000.00,
      "gap_percentage": 1.1,
      "gurobi_time_seconds": 45.2
    },
    "coverage_by_region": {
      "MH": 12,
      "KA": 8,
      "TN": 7
    }
  }
}
```

### 7.4.2 Get Audit Selection History

**Endpoint:** `GET /optimization/audit-selection/history`

**Query Parameters:**
- `start_date`: Start date filter
- `end_date`: End date filter
- `limit`: Number of results

**Response:**
```json
{
  "status": "success",
  "data": {
    "selections": [
      {
        "selection_id": "SEL-2026-W02",
        "selection_date": "2026-01-06",
        "num_selected": 42,
        "total_expected_recovery": 45000000.00,
        "solver_used": "DWAVE_CQM"
      }
    ]
  }
}
```

---

## 7.5 Ring Discovery API

### 7.5.1 Trigger Ring Discovery

**Endpoint:** `POST /optimization/ring-discovery`

**Description:** Run QUBO community detection on suspicious cluster.

**Request:**
```json
{
  "trigger_provider_id": "HOSP-MH-12345",
  "options": {
    "graph_depth": 2,
    "num_communities": 4,
    "solver": "AUTO",
    "time_limit_seconds": 60
  }
}
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "discovery_id": "RING-2026-00123",
    "trigger_provider": "HOSP-MH-12345",
    "graph_stats": {
      "total_nodes": 156,
      "total_edges": 423,
      "node_types": {
        "providers": 12,
        "beneficiaries": 98,
        "doctors": 34,
        "labs": 8,
        "pharmacies": 4
      }
    },
    "ring_detected": {
      "nodes": [
        {"id": "HOSP-MH-12345", "type": "provider"},
        {"id": "DOC-12345", "type": "doctor"},
        {"id": "BEN-ABC123", "type": "beneficiary"}
      ],
      "ring_score": 0.82,
      "modularity": 0.45,
      "evidence_summary": "These 15 entities form a tightly connected suspicious cluster with 3.2x higher internal connection density than expected"
    },
    "solver_info": {
      "solver_used": "DWAVE_BQM",
      "solve_time_seconds": 18.7,
      "num_communities_found": 4
    },
    "benchmark": {
      "louvain_modularity": 0.42,
      "qubo_improvement": "7.1%"
    }
  }
}
```

---

## 7.6 Evidence API

### 7.6.1 Get Evidence Card

**Endpoint:** `GET /evidence/{claim_id}`

**Description:** Retrieve investigator-ready evidence card.

**Response:**
```json
{
  "status": "success",
  "data": {
    "evidence_id": "EVD-CLM-2026-001234",
    "generated_at": "2026-01-13T10:35:00Z",
    "claim_summary": {
      "claim_id": "CLM-2026-001234",
      "provider_name": "City General Hospital",
      "procedure": "Cardiac Surgery Package",
      "amount": 450000.00,
      "fraud_probability": 0.82
    },
    "risk_factors": [
      {
        "factor": "Unusual Claim Amount",
        "description": "Claim amount is 2.8 standard deviations above provider's typical cardiac claims",
        "severity": "HIGH"
      },
      {
        "factor": "Network Connection",
        "description": "Provider shares 23 beneficiaries with previously flagged hospital",
        "severity": "MEDIUM"
      }
    ],
    "provider_context": {
      "risk_tier": "HIGH",
      "total_claims_30d": 145,
      "rejection_rate": 0.18,
      "previous_audits": [
        {
          "date": "2025-06-15",
          "outcome": "PARTIAL_FRAUD",
          "recovery_amount": 1200000.00
        }
      ]
    },
    "recommended_actions": [
      "Verify patient admission records",
      "Cross-check procedure with beneficiary's pre-existing conditions",
      "Investigate shared beneficiary network"
    ],
    "supporting_claims": [
      {
        "claim_id": "CLM-2026-001180",
        "similarity_score": 0.89,
        "common_factors": ["Same procedure", "Same day admission"]
      }
    ]
  }
}
```

---

## 7.7 Health & Status API

### 7.7.1 System Health

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-13T10:40:00Z",
  "components": {
    "api": "healthy",
    "database": "healthy",
    "ml_models": "healthy",
    "quantum_solver": "healthy",
    "cache": "healthy"
  },
  "versions": {
    "api": "1.2.0",
    "fraud_model": "v2.1.0",
    "provider_model": "v1.8.0"
  }
}
```

### 7.7.2 Model Status

**Endpoint:** `GET /models/status`

**Response:**
```json
{
  "status": "success",
  "data": {
    "models": [
      {
        "name": "claim_fraud_model",
        "version": "v2.1.0",
        "status": "active",
        "last_trained": "2026-01-01T00:00:00Z",
        "metrics": {
          "pr_auc": 0.38,
          "brier_score": 0.12
        }
      },
      {
        "name": "provider_risk_model",
        "version": "v1.8.0",
        "status": "active",
        "last_trained": "2026-01-08T00:00:00Z"
      }
    ]
  }
}
```

---

## 7.8 Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `INVALID_REQUEST` | 400 | Malformed request body |
| `MISSING_FIELD` | 400 | Required field missing |
| `INVALID_PROCEDURE_CODE` | 400 | Unknown procedure code |
| `PROVIDER_NOT_FOUND` | 404 | Provider ID not found |
| `CLAIM_NOT_FOUND` | 404 | Claim ID not found |
| `UNAUTHORIZED` | 401 | Invalid or missing token |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `RATE_LIMITED` | 429 | Too many requests |
| `SOLVER_TIMEOUT` | 504 | Optimization solver timeout |
| `INTERNAL_ERROR` | 500 | Internal server error |

---

## 7.9 Rate Limits

| Endpoint | Rate Limit |
|----------|------------|
| `/claims/score` | 100 req/sec |
| `/claims/score/batch` | 10 req/sec |
| `/providers/*` | 50 req/sec |
| `/optimization/*` | 5 req/min |
| `/evidence/*` | 20 req/sec |

---

## 7.10 OpenAPI Specification

Full OpenAPI 3.0 specification available at:
```
https://api.pmjay-risk.qgai.in/v1/openapi.json
```

---

*Next: [08_evaluation_framework.md](./08_evaluation_framework.md)*
