"""
PM-JAY Risk Profiling Engine - QUBO Ring-Core Discovery

Binary Quadratic Model (BQM) for community detection via modularity maximization.

This module detects collusion rings in provider-beneficiary networks using
quantum annealing to find optimal community structure.

Reference: PRD Section 04.3 - QUBO Ring-Core Discovery
Mathematical Formulation: PRD Section 02.6 - Problem 2
Academic Reference: Negre et al. (2020) "Detecting multiple communities using quantum annealing"
"""

import time
from typing import Dict, List, Optional, Tuple, Set
from datetime import datetime
from dataclasses import dataclass
import numpy as np
import networkx as nx
from loguru import logger

# D-Wave imports
try:
    import dimod
    from dimod import BinaryQuadraticModel
    from dwave.system import LeapHybridBQMSampler
    from dwave.samplers import SimulatedAnnealingSampler
    DWAVE_AVAILABLE = True
except ImportError:
    DWAVE_AVAILABLE = False
    logger.warning("D-Wave Ocean SDK not available. Using classical fallbacks only.")

# Classical community detection
try:
    import community as community_louvain
    LOUVAIN_AVAILABLE = True
except ImportError:
    LOUVAIN_AVAILABLE = False

try:
    import leidenalg
    import igraph as ig
    LEIDEN_AVAILABLE = True
except ImportError:
    LEIDEN_AVAILABLE = False

from ..config import qubo_ring_config
from ..data.schemas import RingDiscoveryResult


@dataclass
class SuspiciousSubgraph:
    """
    Container for a suspicious subgraph to analyze.

    Attributes:
        graph: NetworkX Graph object
        trigger_node: The node that triggered the investigation
        node_types: Dictionary mapping node IDs to entity types
    """
    graph: nx.Graph
    trigger_node: str
    node_types: Dict[str, str]  # {node_id: "provider" | "beneficiary" | "doctor" | etc.}


class QUBORingDiscovery:
    """
    QUBO-based community detection for fraud ring discovery.

    Uses modularity maximization to identify tightly connected suspicious
    clusters in provider-beneficiary-doctor networks.

    Modularity Q = (1/2m) × Σᵢⱼ [Aᵢⱼ - (kᵢ × kⱼ)/(2m)] × δ(cᵢ, cⱼ)

    Where:
    - Aᵢⱼ = adjacency matrix
    - kᵢ = degree of node i
    - m = total edges
    - cᵢ = community of node i
    - δ = 1 if same community

    Reference: PRD Section 04.3
    """

    def __init__(self, use_quantum: bool = True, time_limit: int = None):
        """
        Initialize the ring discovery module.

        Args:
            use_quantum: Whether to use D-Wave quantum solver
            time_limit: Solver time limit in seconds
        """
        self.use_quantum = use_quantum and DWAVE_AVAILABLE
        self.time_limit = time_limit or qubo_ring_config.time_limit
        self._last_solve_time: float = 0
        self._last_solver_used: str = ""

        if self.use_quantum:
            logger.info("QUBORingDiscovery initialized with D-Wave quantum solver")
        else:
            logger.info("QUBORingDiscovery initialized with classical solver")

    def build_suspicious_subgraph(
        self,
        trigger_provider: str,
        claims_df,
        providers_df=None,
        depth: int = 2
    ) -> SuspiciousSubgraph:
        """
        Build a local subgraph around a suspicious provider.

        Args:
            trigger_provider: Provider ID that triggered investigation
            claims_df: Claims DataFrame
            providers_df: Provider metadata (optional)
            depth: BFS depth for graph expansion

        Returns:
            SuspiciousSubgraph for analysis

        Reference: PRD Section 04.3.2
        """
        logger.info(f"Building subgraph around {trigger_provider} with depth={depth}")

        G = nx.Graph()
        node_types = {}

        # Add trigger provider
        G.add_node(trigger_provider)
        node_types[trigger_provider] = "provider"

        # BFS expansion
        visited = {trigger_provider}
        frontier = [trigger_provider]

        for d in range(depth):
            new_frontier = []

            for node in frontier:
                # Find connected entities based on claims
                if node_types.get(node) == "provider":
                    # Provider -> Beneficiaries via claims
                    provider_claims = claims_df[claims_df['provider_id'] == node]
                    for _, claim in provider_claims.iterrows():
                        ben_id = claim['beneficiary_id']
                        if ben_id not in visited:
                            G.add_node(ben_id)
                            node_types[ben_id] = "beneficiary"
                            G.add_edge(node, ben_id, weight=1)
                            visited.add(ben_id)
                            new_frontier.append(ben_id)

                        # Provider -> Doctor
                        doc_id = claim.get('attending_physician')
                        if doc_id and doc_id not in visited:
                            G.add_node(doc_id)
                            node_types[doc_id] = "doctor"
                            G.add_edge(node, doc_id, weight=1)
                            visited.add(doc_id)
                            new_frontier.append(doc_id)

                elif node_types.get(node) == "beneficiary":
                    # Beneficiary -> Other Providers
                    ben_claims = claims_df[claims_df['beneficiary_id'] == node]
                    for _, claim in ben_claims.iterrows():
                        prov_id = claim['provider_id']
                        if prov_id not in visited:
                            G.add_node(prov_id)
                            node_types[prov_id] = "provider"
                            G.add_edge(node, prov_id, weight=1)
                            visited.add(prov_id)
                            new_frontier.append(prov_id)

            frontier = new_frontier
            logger.debug(f"Depth {d+1}: added {len(new_frontier)} nodes")

        # Add edge weights based on claim frequency
        for u, v in G.edges():
            if node_types.get(u) == "provider" and node_types.get(v) == "beneficiary":
                count = len(claims_df[
                    (claims_df['provider_id'] == u) &
                    (claims_df['beneficiary_id'] == v)
                ])
                G[u][v]['weight'] = count
            elif node_types.get(u) == "beneficiary" and node_types.get(v) == "provider":
                count = len(claims_df[
                    (claims_df['provider_id'] == v) &
                    (claims_df['beneficiary_id'] == u)
                ])
                G[u][v]['weight'] = count

        logger.info(f"Built subgraph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
        return SuspiciousSubgraph(graph=G, trigger_node=trigger_provider, node_types=node_types)

    def build_modularity_bqm(
        self,
        G: nx.Graph,
        num_communities: int = 4,
        penalty_strength: float = None
    ) -> "BinaryQuadraticModel":
        """
        Build QUBO for modularity maximization using super-node encoding.

        Each node i has k binary variables (one per community):
        x_{i,c} = 1 if node i assigned to community c

        MAXIMIZE: Q = Σᵢⱼ Σc Bᵢⱼ × xᵢc × xⱼc

        With one-hot constraint: Σc xᵢc = 1

        Reference: PRD Section 04.3.4, 04.3.5
        Based on: Negre et al. (2020)
        """
        if not DWAVE_AVAILABLE:
            raise RuntimeError("D-Wave SDK not available")

        nodes = list(G.nodes())
        n = len(nodes)
        k = num_communities
        m = G.number_of_edges()

        if m == 0:
            raise ValueError("Graph has no edges")

        logger.info(f"Building modularity BQM: {n} nodes, {k} communities")

        # Compute modularity matrix B
        # B[i,j] = A[i,j] - (k_i * k_j) / (2m)
        A = nx.adjacency_matrix(G).toarray()
        degrees = np.array([G.degree(node) for node in nodes])
        B = A - np.outer(degrees, degrees) / (2 * m)

        # Auto-compute penalty if not provided
        if penalty_strength is None:
            penalty_strength = qubo_ring_config.penalty_strength_multiplier * np.max(np.abs(B))

        logger.debug(f"Penalty strength: {penalty_strength}")

        # Build QUBO
        linear = {}
        quadratic = {}

        # Variable naming: "node_community"
        def var_name(node_idx: int, comm_idx: int) -> str:
            return f"{nodes[node_idx]}_c{comm_idx}"

        # Modularity terms: -Bᵢⱼ × xᵢc × xⱼc for same community
        # (negative because we minimize)
        for i in range(n):
            for j in range(i + 1, n):
                for c in range(k):
                    vi = var_name(i, c)
                    vj = var_name(j, c)
                    # Add to quadratic (negate B for minimization)
                    key = (vi, vj) if vi < vj else (vj, vi)
                    quadratic[key] = quadratic.get(key, 0) - B[i, j]

        # One-hot penalty: P × (Σc xᵢc - 1)²
        # Expands to: P × (Σc xᵢc² - 2Σc xᵢc + 1)
        # Since x² = x for binary: P × (-Σc xᵢc + 1 + 2Σc≠c' xᵢc × xᵢc')
        for i in range(n):
            # Linear terms: -P per variable
            for c in range(k):
                vi = var_name(i, c)
                linear[vi] = linear.get(vi, 0) - penalty_strength

            # Quadratic terms: +2P for pairs within same node
            for c1 in range(k):
                for c2 in range(c1 + 1, k):
                    vi1 = var_name(i, c1)
                    vi2 = var_name(i, c2)
                    key = (vi1, vi2) if vi1 < vi2 else (vi2, vi1)
                    quadratic[key] = quadratic.get(key, 0) + 2 * penalty_strength

        bqm = BinaryQuadraticModel(linear, quadratic, 0.0, dimod.BINARY)
        logger.info(f"BQM built: {len(bqm.variables)} variables, {len(bqm.quadratic)} quadratic terms")

        return bqm

    def solve(
        self,
        subgraph: SuspiciousSubgraph,
        num_communities: int = None,
        solver: str = "AUTO"
    ) -> RingDiscoveryResult:
        """
        Detect fraud ring in the suspicious subgraph.

        Args:
            subgraph: SuspiciousSubgraph to analyze
            num_communities: Number of communities to detect
            solver: Solver to use ("DWAVE_BQM", "LOUVAIN", "LEIDEN", "SA", "AUTO")

        Returns:
            RingDiscoveryResult with detected ring
        """
        num_communities = num_communities or qubo_ring_config.default_num_communities

        logger.info(f"Solving ring discovery: {subgraph.graph.number_of_nodes()} nodes, solver={solver}")

        start_time = time.time()

        # Check graph size
        if subgraph.graph.number_of_nodes() > qubo_ring_config.max_nodes:
            logger.warning(f"Graph too large ({subgraph.graph.number_of_nodes()} > {qubo_ring_config.max_nodes}), using classical")
            solver = "LOUVAIN" if LOUVAIN_AVAILABLE else "LEIDEN"

        # Auto-select solver
        if solver == "AUTO":
            if self.use_quantum and subgraph.graph.number_of_nodes() <= qubo_ring_config.max_nodes:
                solver = "DWAVE_BQM"
            elif LOUVAIN_AVAILABLE:
                solver = "LOUVAIN"
            elif LEIDEN_AVAILABLE:
                solver = "LEIDEN"
            else:
                solver = "SA"

        # Solve
        try:
            if solver == "DWAVE_BQM" and DWAVE_AVAILABLE:
                communities, modularity = self._solve_dwave_bqm(subgraph.graph, num_communities)
            elif solver == "LOUVAIN" and LOUVAIN_AVAILABLE:
                communities, modularity = self._solve_louvain(subgraph.graph)
            elif solver == "LEIDEN" and LEIDEN_AVAILABLE:
                communities, modularity = self._solve_leiden(subgraph.graph)
            else:
                communities, modularity = self._solve_simulated_annealing(subgraph.graph, num_communities)
        except Exception as e:
            logger.error(f"Solver {solver} failed: {e}")
            communities = {n: 0 for n in subgraph.graph.nodes()}
            modularity = 0

        solve_time = time.time() - start_time
        self._last_solve_time = solve_time
        self._last_solver_used = solver

        # Extract fraud ring (most suspicious community)
        ring_nodes, ring_score = self._extract_fraud_ring(
            subgraph.graph, communities, subgraph.trigger_node
        )

        # Group nodes by type
        entity_types = {}
        for node_type in set(subgraph.node_types.values()):
            entity_types[node_type] = [
                n for n in ring_nodes if subgraph.node_types.get(n) == node_type
            ]

        return RingDiscoveryResult(
            discovery_id=f"RING-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            trigger_provider_id=subgraph.trigger_node,
            discovery_date=datetime.utcnow(),
            graph_nodes=subgraph.graph.number_of_nodes(),
            graph_edges=subgraph.graph.number_of_edges(),
            num_communities=len(set(communities.values())),
            ring_nodes=ring_nodes,
            ring_score=ring_score,
            modularity_score=modularity,
            solver_used=solver,
            solve_time_seconds=solve_time,
            evidence_summary=self._generate_evidence_summary(ring_nodes, entity_types, ring_score),
            entity_types=entity_types
        )

    def _solve_dwave_bqm(
        self,
        G: nx.Graph,
        num_communities: int
    ) -> Tuple[Dict[str, int], float]:
        """Solve using D-Wave LeapHybridBQMSampler."""
        bqm = self.build_modularity_bqm(G, num_communities)

        sampler = LeapHybridBQMSampler()
        sampleset = sampler.sample(bqm, time_limit=self.time_limit)

        best = sampleset.first

        # Parse community assignments
        communities = {}
        for var, val in best.sample.items():
            if val == 1 and "_c" in var:
                parts = var.rsplit("_c", 1)
                node = parts[0]
                comm = int(parts[1])
                communities[node] = comm

        # Compute modularity
        modularity = self._compute_modularity(G, communities)

        return communities, modularity

    def _solve_louvain(self, G: nx.Graph) -> Tuple[Dict[str, int], float]:
        """Solve using Louvain algorithm (classical fallback)."""
        partition = community_louvain.best_partition(G)
        modularity = community_louvain.modularity(partition, G)
        return partition, modularity

    def _solve_leiden(self, G: nx.Graph) -> Tuple[Dict[str, int], float]:
        """Solve using Leiden algorithm (classical fallback)."""
        ig_graph = ig.Graph.from_networkx(G)
        partition = leidenalg.find_partition(ig_graph, leidenalg.ModularityVertexPartition)

        # Convert to node -> community dict
        communities = {}
        for comm_idx, community in enumerate(partition):
            for node_idx in community:
                node_name = ig_graph.vs[node_idx]['_nx_name']
                communities[node_name] = comm_idx

        return communities, partition.modularity

    def _solve_simulated_annealing(
        self,
        G: nx.Graph,
        num_communities: int
    ) -> Tuple[Dict[str, int], float]:
        """Solve using simulated annealing (classical fallback)."""
        bqm = self.build_modularity_bqm(G, num_communities)

        sampler = SimulatedAnnealingSampler()
        sampleset = sampler.sample(bqm, num_reads=1000, num_sweeps=1000)

        best = sampleset.first

        # Parse communities
        communities = {}
        for var, val in best.sample.items():
            if val == 1 and "_c" in var:
                parts = var.rsplit("_c", 1)
                node = parts[0]
                comm = int(parts[1])
                communities[node] = comm

        # Handle nodes with no assignment
        for node in G.nodes():
            if node not in communities:
                communities[node] = 0

        modularity = self._compute_modularity(G, communities)
        return communities, modularity

    def _compute_modularity(self, G: nx.Graph, communities: Dict[str, int]) -> float:
        """Compute modularity score for a partition."""
        try:
            # Group nodes by community
            comm_sets = {}
            for node, comm in communities.items():
                if comm not in comm_sets:
                    comm_sets[comm] = set()
                comm_sets[comm].add(node)

            # Use NetworkX modularity
            return nx.algorithms.community.modularity(G, comm_sets.values())
        except Exception:
            return 0.0

    def _extract_fraud_ring(
        self,
        G: nx.Graph,
        communities: Dict[str, int],
        trigger_node: str
    ) -> Tuple[List[str], float]:
        """
        Extract the most suspicious community as the fraud ring.

        Criteria:
        - Contains the trigger node
        - Highest internal edge density
        - Smallest community with significant size

        Reference: PRD Section 04.3.5 - extract_fraud_ring
        """
        # Group nodes by community
        comm_nodes = {}
        for node, comm in communities.items():
            comm_nodes.setdefault(comm, []).append(node)

        # Find community containing trigger
        trigger_comm = communities.get(trigger_node, 0)

        # Score each community
        scores = {}
        for comm, nodes in comm_nodes.items():
            if len(nodes) < 2:
                scores[comm] = 0
                continue

            subgraph = G.subgraph(nodes)
            density = nx.density(subgraph)
            avg_degree = sum(dict(subgraph.degree()).values()) / len(nodes)

            # Bonus for containing trigger
            trigger_bonus = 1.5 if comm == trigger_comm else 1.0

            scores[comm] = density * avg_degree * trigger_bonus

        # Select best community
        if scores:
            best_comm = max(scores, key=scores.get)
            return comm_nodes[best_comm], scores[best_comm]
        else:
            return [trigger_node], 0.0

    def _generate_evidence_summary(
        self,
        ring_nodes: List[str],
        entity_types: Dict[str, List[str]],
        ring_score: float
    ) -> str:
        """Generate human-readable evidence summary."""
        num_providers = len(entity_types.get("provider", []))
        num_beneficiaries = len(entity_types.get("beneficiary", []))
        num_doctors = len(entity_types.get("doctor", []))

        summary = f"Detected suspicious cluster of {len(ring_nodes)} entities "
        summary += f"(ring score: {ring_score:.2f}). "
        summary += f"Includes {num_providers} providers, {num_beneficiaries} beneficiaries"
        if num_doctors > 0:
            summary += f", {num_doctors} doctors"
        summary += ". Recommend detailed investigation of shared claims and referral patterns."

        return summary
