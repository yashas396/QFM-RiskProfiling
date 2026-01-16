"""
PM-JAY Risk Profiling Engine - API Routes

FastAPI endpoints for claim scoring, provider risk,
audit optimization, and ring discovery.

Reference: PRD Section 05 - API Specifications
"""

import time
import uuid
from typing import List, Dict, Any
from datetime import datetime

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from loguru import logger

from .schemas import (
    # Health
    HealthResponse, ServiceStatus,
    # Claim Scoring
    ClaimScoringRequest, ClaimScoringResponse, ClaimScoreResult,
    RiskTierEnum, RoutingDecisionEnum,
    # Provider Risk
    ProviderRiskRequest, ProviderRiskResponse, ProviderScoreResult,
    # Audit Optimization
    AuditOptimizationRequest, AuditOptimizationResponse, SelectedProvider,
    # Ring Discovery
    RingDiscoveryRequest, RingDiscoveryResponse, RingEvidence, RingMember,
    # Benchmark
    BenchmarkRequest, BenchmarkResponse,
    # Batch
    BatchJobRequest, BatchJobStatus,
    SolverTypeEnum
)
from .dependencies import (
    get_service_container,
    get_claim_service,
    get_provider_scorer,
    get_evidence_generator,
    get_audit_selector,
    get_ring_discoverer,
    get_benchmark,
    ServiceContainer
)
from ..quantum.audit_selection import create_problem_from_scores, AuditSelectionProblem
from ..config import settings


# Create router
router = APIRouter()


# =============================================================================
# HEALTH & STATUS ENDPOINTS
# =============================================================================

@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check(
    container: ServiceContainer = Depends(get_service_container)
):
    """
    Health check endpoint.

    Returns system status including D-Wave quantum availability.
    """
    start = time.time()

    services = []
    overall_status = "healthy"

    # Check each service
    health = container.health_check()

    for service_name, status in health.items():
        service_status = ServiceStatus(
            name=service_name,
            status=status if status in ["healthy", "available"] else "degraded",
            details={"note": status}
        )
        services.append(service_status)

        if status not in ["healthy", "available", "not_loaded", "unavailable"]:
            overall_status = "degraded"

    latency = (time.time() - start) * 1000

    return HealthResponse(
        status=overall_status,
        version=settings.api_version,
        timestamp=datetime.utcnow(),
        services=services,
        quantum_available=container.quantum_available
    )


@router.get("/ready", tags=["Health"])
async def readiness_check():
    """Kubernetes readiness probe."""
    return {"status": "ready"}


@router.get("/live", tags=["Health"])
async def liveness_check():
    """Kubernetes liveness probe."""
    return {"status": "live"}


# =============================================================================
# CLAIM SCORING ENDPOINTS
# =============================================================================

@router.post("/claims/score", response_model=ClaimScoringResponse, tags=["Claims"])
async def score_claims(
    request: ClaimScoringRequest,
    container: ServiceContainer = Depends(get_service_container)
):
    """
    Score claims for fraud risk.

    Accepts batch of claims and returns fraud probability,
    risk tier, and routing decision for each.

    PRD Reference: Section 03.1 - Claim Fraud Model
    """
    start = time.time()
    request_id = str(uuid.uuid4())

    logger.info(f"Scoring {len(request.claims)} claims [request_id={request_id}]")

    try:
        results = []
        tier_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}

        claim_service = container.claim_service
        evidence_gen = container.evidence_generator

        for claim_input in request.claims:
            # Convert to dict for processing
            claim_dict = claim_input.dict()

            # Score the claim
            try:
                score_result = claim_service.score_claim(claim_dict)

                # Determine risk tier
                prob = score_result.get("fraud_probability", 0)
                if prob >= 0.8:
                    tier = RiskTierEnum.CRITICAL
                elif prob >= 0.5:
                    tier = RiskTierEnum.HIGH
                elif prob >= 0.2:
                    tier = RiskTierEnum.MEDIUM
                else:
                    tier = RiskTierEnum.LOW

                # Determine routing
                if prob >= 0.8:
                    routing = RoutingDecisionEnum.SPECIAL_INVESTIGATION
                elif prob >= 0.5:
                    routing = RoutingDecisionEnum.ENHANCED_REVIEW
                elif prob >= 0.2:
                    routing = RoutingDecisionEnum.STANDARD_REVIEW
                else:
                    routing = RoutingDecisionEnum.AUTO_APPROVE

                tier_counts[tier.value] += 1

                # Build result
                result = ClaimScoreResult(
                    claim_id=claim_input.claim_id,
                    fraud_probability=prob,
                    risk_tier=tier,
                    routing_decision=routing
                )

                # Add explanations if requested
                if request.include_explanations:
                    result.top_risk_factors = score_result.get("top_features", [])

                # Add evidence card if requested
                if request.include_evidence_card and prob >= 0.5:
                    evidence = evidence_gen.generate(
                        claim_dict,
                        score_result,
                        include_network=True
                    )
                    result.evidence_card = evidence

                results.append(result)

            except Exception as e:
                logger.warning(f"Failed to score claim {claim_input.claim_id}: {e}")
                results.append(ClaimScoreResult(
                    claim_id=claim_input.claim_id,
                    fraud_probability=0.5,
                    risk_tier=RiskTierEnum.MEDIUM,
                    routing_decision=RoutingDecisionEnum.STANDARD_REVIEW
                ))

        processing_time = (time.time() - start) * 1000

        return ClaimScoringResponse(
            request_id=request_id,
            timestamp=datetime.utcnow(),
            num_claims=len(request.claims),
            processing_time_ms=processing_time,
            results=results,
            summary=tier_counts
        )

    except Exception as e:
        logger.error(f"Claim scoring failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# PROVIDER RISK ENDPOINTS
# =============================================================================

@router.post("/providers/risk", response_model=ProviderRiskResponse, tags=["Providers"])
async def score_providers(
    request: ProviderRiskRequest,
    container: ServiceContainer = Depends(get_service_container)
):
    """
    Score providers for fraud risk.

    Analyzes provider behavior patterns and returns composite
    risk scores with component breakdown.

    PRD Reference: Section 03.2 - Provider Risk Scoring
    """
    start = time.time()
    request_id = str(uuid.uuid4())

    logger.info(f"Scoring {len(request.providers)} providers [request_id={request_id}]")

    try:
        provider_scorer = container.provider_scorer

        # Convert providers to DataFrame
        providers_data = [p.dict() for p in request.providers]
        providers_df = pd.DataFrame(providers_data)

        # Use provided claims data or empty DataFrame
        if request.claims_data:
            claims_df = pd.DataFrame(request.claims_data)
        else:
            claims_df = pd.DataFrame()

        # Score all providers
        if not claims_df.empty:
            scores_df = provider_scorer.score_all_providers(claims_df, providers_df)
        else:
            # Return default scores if no claims data
            scores_df = providers_df.copy()
            scores_df['risk_score_composite'] = 0.5
            scores_df['risk_tier'] = 'medium'

        results = []
        for _, row in scores_df.iterrows():
            score = row.get('risk_score_composite', 0.5)

            if score >= 0.8:
                tier = RiskTierEnum.CRITICAL
            elif score >= 0.5:
                tier = RiskTierEnum.HIGH
            elif score >= 0.2:
                tier = RiskTierEnum.MEDIUM
            else:
                tier = RiskTierEnum.LOW

            result = ProviderScoreResult(
                provider_id=row['provider_id'],
                provider_name=row.get('provider_name'),
                risk_score_composite=score,
                risk_tier=tier,
                component_scores={
                    "volume": row.get('volume_score', 0),
                    "amount": row.get('amount_score', 0),
                    "pattern": row.get('pattern_score', 0),
                    "network": row.get('network_score', 0)
                },
                peer_percentile=row.get('peer_percentile'),
                anomaly_flags=row.get('anomaly_flags', []),
                expected_fraud_recovery=row.get('expected_recovery', 0)
            )
            results.append(result)

        processing_time = (time.time() - start) * 1000

        return ProviderRiskResponse(
            request_id=request_id,
            timestamp=datetime.utcnow(),
            num_providers=len(request.providers),
            processing_time_ms=processing_time,
            results=results,
            summary={
                "critical": len([r for r in results if r.risk_tier == RiskTierEnum.CRITICAL]),
                "high": len([r for r in results if r.risk_tier == RiskTierEnum.HIGH]),
                "medium": len([r for r in results if r.risk_tier == RiskTierEnum.MEDIUM]),
                "low": len([r for r in results if r.risk_tier == RiskTierEnum.LOW])
            }
        )

    except Exception as e:
        logger.error(f"Provider scoring failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# AUDIT OPTIMIZATION ENDPOINTS
# =============================================================================

@router.post("/audit/optimize", response_model=AuditOptimizationResponse, tags=["Audit"])
async def optimize_audit_selection(
    request: AuditOptimizationRequest,
    container: ServiceContainer = Depends(get_service_container)
):
    """
    QUBO-based audit selection optimization.

    Solves constrained knapsack problem to select optimal
    set of providers for investigation.

    PRD Reference: Section 04.2 - QUBO Audit Selection
    """
    start = time.time()
    request_id = str(uuid.uuid4())

    logger.info(f"Optimizing audit selection for {len(request.provider_scores)} providers")

    try:
        audit_selector = container.audit_selector

        # Convert provider scores to DataFrame
        scores_df = pd.DataFrame(request.provider_scores)

        # Ensure required columns
        if 'provider_id' not in scores_df.columns:
            raise HTTPException(400, "provider_scores must contain 'provider_id'")

        if 'risk_score_composite' not in scores_df.columns:
            scores_df['risk_score_composite'] = 0.5

        if 'expected_recovery' not in scores_df.columns:
            # Estimate from risk score
            scores_df['expected_recovery'] = scores_df['risk_score_composite'] * 1000000

        # Create problem
        problem = create_problem_from_scores(
            scores_df,
            budget=request.budget,
            capacity=request.capacity
        )

        # Apply custom audit costs if provided
        if request.audit_costs:
            for i, pid in enumerate(problem.provider_ids):
                if pid in request.audit_costs:
                    problem.costs[i] = request.audit_costs[pid]

        # Map solver type
        solver_map = {
            SolverTypeEnum.AUTO: "AUTO",
            SolverTypeEnum.DWAVE_CQM: "DWAVE_CQM",
            SolverTypeEnum.ORTOOLS: "ORTOOLS",
            SolverTypeEnum.SIMULATED_ANNEALING: "SA"
        }
        solver = solver_map.get(request.solver, "AUTO")

        # Solve
        result = audit_selector.solve(problem, solver=solver)

        # Build selected providers list
        selected = []
        for i, pid in enumerate(problem.provider_ids):
            if result.selected_providers.get(pid, False):
                selected.append(SelectedProvider(
                    provider_id=pid,
                    risk_score=scores_df.loc[scores_df['provider_id'] == pid, 'risk_score_composite'].iloc[0],
                    expected_recovery=problem.expected_recovery[i],
                    audit_cost=problem.costs[i]
                ))

        processing_time = (time.time() - start) * 1000

        return AuditOptimizationResponse(
            request_id=request_id,
            timestamp=datetime.utcnow(),
            solver_used=result.solver_used,
            solve_time_seconds=result.solve_time_seconds,
            is_feasible=result.is_feasible,
            objective_value=result.objective_value,
            num_selected=result.num_selected,
            total_audit_cost=result.total_cost,
            budget_utilization=result.budget_utilization,
            capacity_utilization=result.num_selected / request.capacity,
            selected_providers=selected,
            quantum_metrics=result.quantum_metrics
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Audit optimization failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# RING DISCOVERY ENDPOINTS
# =============================================================================

@router.post("/ring/discover", response_model=RingDiscoveryResponse, tags=["Ring"])
async def discover_rings(
    request: RingDiscoveryRequest,
    container: ServiceContainer = Depends(get_service_container)
):
    """
    QUBO-based collusion ring discovery.

    Builds suspicious subgraph and performs modularity
    maximization to detect fraud rings.

    PRD Reference: Section 04.3 - QUBO Ring Discovery
    """
    start = time.time()
    request_id = str(uuid.uuid4())

    logger.info(f"Ring discovery for trigger: {request.trigger_provider_id}")

    try:
        ring_discoverer = container.ring_discoverer

        # Get claims data
        if request.claims_data:
            claims_df = pd.DataFrame(request.claims_data)
        else:
            raise HTTPException(400, "claims_data is required for ring discovery")

        # Build suspicious subgraph
        subgraph = ring_discoverer.build_suspicious_subgraph(
            trigger_provider=request.trigger_provider_id,
            claims_df=claims_df,
            depth=request.subgraph_depth
        )

        if subgraph.graph.number_of_nodes() < 3:
            return RingDiscoveryResponse(
                request_id=request_id,
                timestamp=datetime.utcnow(),
                solver_used="none",
                solve_time_seconds=0,
                subgraph_nodes=subgraph.graph.number_of_nodes(),
                subgraph_edges=subgraph.graph.number_of_edges(),
                modularity_score=0,
                num_communities=0,
                rings_detected=[],
                trigger_community_id=-1
            )

        # Map solver type
        solver_map = {
            SolverTypeEnum.AUTO: "AUTO",
            SolverTypeEnum.DWAVE_BQM: "DWAVE_BQM",
            SolverTypeEnum.LOUVAIN: "LOUVAIN",
            SolverTypeEnum.SIMULATED_ANNEALING: "SA"
        }
        solver = solver_map.get(request.solver, "AUTO")

        # Solve
        result = ring_discoverer.solve(
            subgraph,
            num_communities=request.num_communities,
            solver=solver
        )

        # Build ring evidence
        rings_detected = []
        communities = result.communities

        for comm_id, members in communities.items():
            if len(members) >= 2:
                ring_members = []
                for entity_id in members:
                    node_data = subgraph.graph.nodes.get(entity_id, {})
                    ring_members.append(RingMember(
                        entity_id=entity_id,
                        entity_type=node_data.get('type', 'unknown'),
                        entity_name=node_data.get('name'),
                        community_id=comm_id,
                        degree=subgraph.graph.degree(entity_id),
                        connection_strength=sum(
                            d.get('weight', 1)
                            for _, _, d in subgraph.graph.edges(entity_id, data=True)
                        )
                    ))

                # Calculate internal edges
                internal_edges = sum(
                    1 for u, v in subgraph.graph.edges()
                    if u in members and v in members
                )

                rings_detected.append(RingEvidence(
                    ring_id=comm_id,
                    members=ring_members,
                    internal_edges=internal_edges,
                    total_claims=sum(m.degree for m in ring_members) // 2,
                    total_amount=0,  # Would need claims data
                    cohesion_score=internal_edges / max(1, len(members) * (len(members) - 1) / 2),
                    evidence_summary=f"Ring of {len(members)} entities with {internal_edges} internal connections"
                ))

        # Find trigger's community
        trigger_comm = -1
        for comm_id, members in communities.items():
            if request.trigger_provider_id in members:
                trigger_comm = comm_id
                break

        trigger_ring = next(
            (r for r in rings_detected if r.ring_id == trigger_comm),
            None
        )

        processing_time = time.time() - start

        return RingDiscoveryResponse(
            request_id=request_id,
            timestamp=datetime.utcnow(),
            solver_used=result.solver_used,
            solve_time_seconds=result.solve_time_seconds,
            subgraph_nodes=subgraph.graph.number_of_nodes(),
            subgraph_edges=subgraph.graph.number_of_edges(),
            modularity_score=result.modularity_score,
            num_communities=len(communities),
            rings_detected=rings_detected,
            trigger_community_id=trigger_comm,
            trigger_ring=trigger_ring,
            quantum_metrics=result.quantum_metrics
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ring discovery failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# BENCHMARK ENDPOINTS
# =============================================================================

@router.post("/benchmark/run", response_model=BenchmarkResponse, tags=["Benchmark"])
async def run_benchmark(
    request: BenchmarkRequest,
    background_tasks: BackgroundTasks,
    container: ServiceContainer = Depends(get_service_container)
):
    """
    Run quantum vs classical solver benchmarks.

    PRD Reference: Section 04.4 - Benchmarking Protocol
    """
    request_id = str(uuid.uuid4())

    logger.info(f"Running {request.problem_type} benchmark, size={request.problem_size}")

    try:
        from ..data.synthetic_data import SyntheticDataGenerator

        # Generate test data
        generator = SyntheticDataGenerator(seed=42)
        dataset = generator.generate_complete_dataset(
            num_providers=request.problem_size
        )

        benchmark = container.benchmark

        if request.problem_type == "audit_selection":
            # Create problem
            scores_df = pd.DataFrame({
                'provider_id': dataset['providers']['provider_id'],
                'risk_score_composite': 0.5,
                'expected_recovery': 1000000
            })
            problem = create_problem_from_scores(scores_df, budget=5000000, capacity=50)

            result = benchmark.benchmark_audit_selection(
                problem,
                num_dwave_runs=request.num_runs,
                num_classical_runs=max(3, request.num_runs // 3)
            )

        elif request.problem_type == "ring_discovery":
            ring_discoverer = container.ring_discoverer
            trigger = dataset['providers']['provider_id'].iloc[0]
            subgraph = ring_discoverer.build_suspicious_subgraph(
                trigger, dataset['claims'], depth=2
            )

            result = benchmark.benchmark_ring_discovery(
                subgraph,
                num_communities=4,
                num_dwave_runs=request.num_runs,
                num_classical_runs=max(3, request.num_runs // 3)
            )
        else:
            raise HTTPException(400, f"Unknown problem_type: {request.problem_type}")

        return BenchmarkResponse(
            request_id=request_id,
            timestamp=datetime.utcnow(),
            problem_type=result.problem_type,
            problem_size=result.problem_size,
            num_runs=result.num_runs,
            solver_results=result.solvers,
            comparison_metrics=result.comparison,
            prd_criteria_met={
                k: v for k, v in result.comparison.items()
                if k.startswith('meets_')
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Benchmark failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# BATCH JOB ENDPOINTS
# =============================================================================

# In-memory job store (for MVP; use Redis/DB in production)
_batch_jobs: Dict[str, BatchJobStatus] = {}


@router.post("/batch/submit", response_model=BatchJobStatus, tags=["Batch"])
async def submit_batch_job(
    request: BatchJobRequest,
    background_tasks: BackgroundTasks
):
    """
    Submit a batch processing job.

    Jobs run asynchronously; use /batch/status to check progress.
    """
    job_id = str(uuid.uuid4())

    job = BatchJobStatus(
        job_id=job_id,
        job_type=request.job_type,
        status="queued",
        progress_pct=0,
        created_at=datetime.utcnow()
    )
    _batch_jobs[job_id] = job

    # Add to background tasks
    background_tasks.add_task(
        _run_batch_job,
        job_id,
        request
    )

    return job


@router.get("/batch/status/{job_id}", response_model=BatchJobStatus, tags=["Batch"])
async def get_batch_status(job_id: str):
    """Get status of a batch job."""
    if job_id not in _batch_jobs:
        raise HTTPException(404, f"Job not found: {job_id}")
    return _batch_jobs[job_id]


async def _run_batch_job(job_id: str, request: BatchJobRequest):
    """Background task to run batch job."""
    job = _batch_jobs[job_id]
    job.status = "running"
    job.started_at = datetime.utcnow()

    try:
        container = get_service_container()

        if request.job_type == "claim_scoring":
            # Process claims in batches
            claims = request.input_data or []
            total = len(claims)
            results = []

            for i, claim in enumerate(claims):
                score = container.claim_service.score_claim(claim)
                results.append(score)
                job.progress_pct = (i + 1) / total * 100

            job.result_summary = {
                "total_processed": total,
                "high_risk_count": len([r for r in results if r.get('fraud_probability', 0) >= 0.5])
            }

        elif request.job_type == "provider_risk":
            providers_df = pd.DataFrame(request.input_data or [])
            claims_df = pd.DataFrame(request.parameters.get('claims_data', []))

            if not providers_df.empty and not claims_df.empty:
                scores = container.provider_scorer.score_all_providers(claims_df, providers_df)
                job.result_summary = {
                    "total_scored": len(scores),
                    "high_risk_count": len(scores[scores['risk_score_composite'] >= 0.5])
                }
            else:
                job.result_summary = {"total_scored": 0}

        job.status = "completed"
        job.completed_at = datetime.utcnow()
        job.progress_pct = 100

    except Exception as e:
        job.status = "failed"
        job.error_message = str(e)
        job.completed_at = datetime.utcnow()
