"""In-memory typed dependency graph for project document relationships.

Supports building from edges, querying upstream/downstream relationships,
and traversing for impact propagation.  Scoped per project.
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import TYPE_CHECKING

from .models import DependencyEdge, GovernancePolicy, create_edge_id

if TYPE_CHECKING:
    pass

# Default weight by consequence policy, used when auto-creating edges.
_CONSEQUENCE_WEIGHTS: dict[str, int] = {
    "blocking": 10,
    "material": 7,
    "advisory": 3,
    "export_critical": 10,
}

# Placeholder revision used when auto-creating edges from document dicts.
_INITIAL_REVISION = "0"


class DependencyGraph:
    """In-memory typed dependency graph for project document relationships.

    Scoped per project.  Supports building from edges, querying
    upstream/downstream relationships, and traversing for impact propagation.
    """

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    def __init__(self, project_id: str) -> None:
        self.project_id: str = project_id

        # edge_id → DependencyEdge
        self._edges: dict[str, DependencyEdge] = {}

        # Adjacency lists keyed by document_id.
        # Forward: source → set of target document IDs.
        self._forward: dict[str, set[str]] = defaultdict(set)
        # Reverse: target → set of source document IDs.
        self._reverse: dict[str, set[str]] = defaultdict(set)

        # Edge indices for fast lookup by endpoint.
        # source_document_id → list of edge_ids originating there.
        self._edge_index_from: dict[str, list[str]] = defaultdict(list)
        # target_document_id → list of edge_ids terminating there.
        self._edge_index_to: dict[str, list[str]] = defaultdict(list)

        # Node metadata: document_id → document_type.
        self._node_types: dict[str, str] = {}

    # ------------------------------------------------------------------
    # Edge mutation
    # ------------------------------------------------------------------

    def add_edge(self, edge: DependencyEdge) -> None:
        """Add a typed dependency edge to the graph.

        * Self-referential edges (source == target) are silently skipped.
        * Nodes not yet present are auto-registered; if their type is
          unknown the sentinel ``"unknown"`` is used.
        * Duplicate edge IDs overwrite the previous edge.
        """
        if edge.source_document_id == edge.target_document_id:
            return

        # If replacing an existing edge, clean up old indices first.
        if edge.edge_id in self._edges:
            self.remove_edge(edge.edge_id)

        self._edges[edge.edge_id] = edge

        src, tgt = edge.source_document_id, edge.target_document_id

        self._forward[src].add(tgt)
        self._reverse[tgt].add(src)
        self._edge_index_from[src].append(edge.edge_id)
        self._edge_index_to[tgt].append(edge.edge_id)

        # Register nodes.
        self._ensure_node(src, edge.source_document_type)
        self._ensure_node(tgt, edge.target_document_type)

    def remove_edge(self, edge_id: str) -> bool:
        """Remove an edge by its ID.  Returns ``True`` if removed."""
        edge = self._edges.pop(edge_id, None)
        if edge is None:
            return False

        src, tgt = edge.source_document_id, edge.target_document_id

        # Remove from indices.
        if edge_id in self._edge_index_from.get(src, []):
            self._edge_index_from[src].remove(edge_id)
        if edge_id in self._edge_index_to.get(tgt, []):
            self._edge_index_to[tgt].remove(edge_id)

        # Update adjacency only when no remaining edges connect the pair.
        if not any(
            e.target_document_id == tgt
            for eid in self._edge_index_from.get(src, [])
            if (e := self._edges.get(eid))
        ):
            self._forward[src].discard(tgt)

        if not any(
            e.source_document_id == src
            for eid in self._edge_index_to.get(tgt, [])
            if (e := self._edges.get(eid))
        ):
            self._reverse[tgt].discard(src)

        return True

    # ------------------------------------------------------------------
    # Edge queries
    # ------------------------------------------------------------------

    def get_edge(self, edge_id: str) -> DependencyEdge | None:
        """Return the edge with the given ID, or ``None``."""
        return self._edges.get(edge_id)

    def get_edges_from(self, document_id: str) -> list[DependencyEdge]:
        """All edges where *document_id* is the **source** (downstream deps)."""
        return [
            self._edges[eid]
            for eid in self._edge_index_from.get(document_id, [])
            if eid in self._edges
        ]

    def get_edges_to(self, document_id: str) -> list[DependencyEdge]:
        """All edges where *document_id* is the **target** (upstream deps)."""
        return [
            self._edges[eid]
            for eid in self._edge_index_to.get(document_id, [])
            if eid in self._edges
        ]

    def get_edges_between(self, source_id: str, target_id: str) -> list[DependencyEdge]:
        """All edges from *source_id* to *target_id*."""
        return [e for e in self.get_edges_from(source_id) if e.target_document_id == target_id]

    def get_all_edges(self) -> list[DependencyEdge]:
        """Return every edge in the graph."""
        return list(self._edges.values())

    def get_blocking_edges_to(self, document_id: str) -> list[DependencyEdge]:
        """Edges with *blocking* or *export_critical* consequence targeting this doc."""
        return [
            e
            for e in self.get_edges_to(document_id)
            if e.consequence_policy in ("blocking", "export_critical")
        ]

    def has_edge_between(self, source_id: str, target_id: str) -> bool:
        """Return ``True`` if at least one edge goes from *source_id* to *target_id*."""
        return target_id in self._forward.get(source_id, set())

    # ------------------------------------------------------------------
    # Node queries
    # ------------------------------------------------------------------

    def get_all_nodes(self) -> list[str]:
        """All document IDs present in the graph."""
        return list(self._node_types)

    def get_node_type(self, document_id: str) -> str | None:
        """Return the document type for *document_id*, or ``None``."""
        return self._node_types.get(document_id)

    def has_node(self, document_id: str) -> bool:
        """Return ``True`` if *document_id* is registered in the graph."""
        return document_id in self._node_types

    # ------------------------------------------------------------------
    # Direct neighbours
    # ------------------------------------------------------------------

    def get_downstream(self, document_id: str) -> list[str]:
        """Directly downstream document IDs (targets of edges from this doc)."""
        return list(self._forward.get(document_id, set()))

    def get_upstream(self, document_id: str) -> list[str]:
        """Directly upstream document IDs (sources of edges to this doc)."""
        return list(self._reverse.get(document_id, set()))

    # ------------------------------------------------------------------
    # Transitive traversal (BFS, cycle-safe)
    # ------------------------------------------------------------------

    def get_all_downstream(self, document_id: str) -> list[str]:
        """Transitive closure of all downstream docs via BFS.

        Cycle-safe — each node is visited at most once.  The starting
        node is **not** included in the result.
        """
        return self._bfs(document_id, self._forward)

    def get_all_upstream(self, document_id: str) -> list[str]:
        """Transitive closure of all upstream docs via BFS.

        Cycle-safe — each node is visited at most once.  The starting
        node is **not** included in the result.
        """
        return self._bfs(document_id, self._reverse)

    # ------------------------------------------------------------------
    # Topological sort
    # ------------------------------------------------------------------

    def topological_order(self) -> list[str]:
        """Kahn's algorithm topological sort over all nodes.

        Returns a valid topological ordering when the graph is a DAG.
        If cycles exist, the nodes involved in cycles are appended at the
        end (partial order) so that every node appears exactly once.
        """
        in_degree: dict[str, int] = {n: 0 for n in self._node_types}
        for _src, targets in self._forward.items():
            for tgt in targets:
                if tgt in in_degree:
                    in_degree[tgt] += 1

        queue: deque[str] = deque(n for n, d in in_degree.items() if d == 0)
        result: list[str] = []

        while queue:
            node = queue.popleft()
            result.append(node)
            for neighbour in self._forward.get(node, set()):
                if neighbour in in_degree:
                    in_degree[neighbour] -= 1
                    if in_degree[neighbour] == 0:
                        queue.append(neighbour)

        # Append any remaining nodes (part of cycles) in deterministic order.
        if len(result) < len(self._node_types):
            remaining = sorted(set(self._node_types) - set(result))
            result.extend(remaining)

        return result

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        """Return a JSON-serialisable representation of the graph."""
        return {
            "project_id": self.project_id,
            "nodes": {
                doc_id: {"document_type": doc_type} for doc_id, doc_type in self._node_types.items()
            },
            "edges": [e.model_dump() for e in self._edges.values()],
        }

    # ------------------------------------------------------------------
    # Factory methods
    # ------------------------------------------------------------------

    @staticmethod
    def build_from_edges(project_id: str, edges: list[DependencyEdge]) -> DependencyGraph:
        """Create a graph from a pre-built list of :class:`DependencyEdge` objects."""
        graph = DependencyGraph(project_id)
        for edge in edges:
            graph.add_edge(edge)
        return graph

    @staticmethod
    def build_project_graph(project_id: str, documents: list[dict]) -> DependencyGraph:
        """Build a graph from document dicts.

        Each dict should contain:

        * ``id`` — the document's unique identifier.
        * ``type`` — the document type string.
        * ``dependencies`` — a list of dependency dicts, each with:
            * ``document_id`` — the upstream document's ID (source).
            * ``document_type`` — the upstream document's type.
            * ``relation`` — the dependency relation label.
            * ``impact_level`` — optional override for consequence policy.

        Edges are created with source = the dependency's *document_id*
        (upstream) and target = the current document's *id* (downstream).
        """
        graph = DependencyGraph(project_id)

        # Pre-register all documents so their types are known.
        doc_type_map: dict[str, str] = {}
        for doc in documents:
            doc_id = doc["id"]
            doc_type = doc.get("type", "unknown")
            doc_type_map[doc_id] = doc_type
            graph._ensure_node(doc_id, doc_type)

        for doc in documents:
            target_id = doc["id"]
            target_type = doc_type_map.get(target_id, "unknown")

            for dep in doc.get("dependencies", []):
                source_id = dep["document_id"]
                if source_id == target_id:
                    continue  # skip self-referential

                source_type = dep.get(
                    "document_type",
                    doc_type_map.get(source_id, "unknown"),
                )
                relation = dep.get("relation", "references")
                consequence = dep.get(
                    "impact_level",
                    GovernancePolicy.consequence_for(relation),
                )
                weight = _CONSEQUENCE_WEIGHTS.get(consequence, 3)

                edge = DependencyEdge(
                    edge_id=create_edge_id(),
                    project_id=project_id,
                    source_document_id=source_id,
                    source_document_type=source_type,
                    target_document_id=target_id,
                    target_document_type=target_type,
                    relation=relation,
                    consequence_policy=consequence,
                    weight=weight,
                    source_revision=_INITIAL_REVISION,
                    target_revision=_INITIAL_REVISION,
                )
                graph.add_edge(edge)

        return graph

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _ensure_node(self, document_id: str, document_type: str) -> None:
        """Register a node if not already present.

        Existing nodes keep their type unless the current type is
        ``"unknown"`` and a more specific type is provided.
        """
        existing = self._node_types.get(document_id)
        if existing is None or (existing == "unknown" and document_type != "unknown"):
            self._node_types[document_id] = document_type

    @staticmethod
    def _bfs(start: str, adjacency: dict[str, set[str]]) -> list[str]:
        """BFS traversal from *start* over the given adjacency mapping.

        Returns all reachable nodes **excluding** *start* itself.
        Cycle-safe via a visited set.
        """
        visited: set[str] = {start}
        queue: deque[str] = deque(adjacency.get(start, set()))
        visited.update(queue)
        result: list[str] = []

        while queue:
            node = queue.popleft()
            result.append(node)
            for neighbour in adjacency.get(node, set()):
                if neighbour not in visited:
                    visited.add(neighbour)
                    queue.append(neighbour)

        return result
