"""Graph data model for Graph-Lab.

The module has no Tkinter dependencies, so it can be tested and reused
independently of the GUI.
"""

from __future__ import annotations

UNDIRECTED = "Неориентированный"
DIRECTED = "Ориентированный"
MAX_VERTICES = 100
MAX_CONNECTIONS = 500


class Graph:
    """Store vertices and connections and compute graph matrices."""

    def __init__(self) -> None:
        self.directed = False
        self.vertices: dict[int, tuple[int, int]] = {}
        self.edges: list[tuple[int, int]] = []
        self.arcs: list[tuple[int, int]] = []
        self.edge_labels: dict[tuple[int, int], str] = {}

    @property
    def connections(self) -> list[tuple[int, int]]:
        """Connections of the current graph type (edges or arcs)."""
        return self.arcs if self.directed else self.edges

    def connection_between(self, first: int, second: int) -> tuple[int, int]:
        """Return a connection tuple in the canonical form for the graph type."""
        if self.directed:
            return first, second
        return tuple(sorted((first, second)))

    def next_free_vertex_id(self) -> int:
        vertex = 1
        while vertex in self.vertices:
            vertex += 1
        return vertex

    def next_free_edge_label(self) -> str:
        used = set(self.edge_labels.values())
        number = 1
        while f"e{number}" in used:
            number += 1
        return f"e{number}"

    def add_vertex(self, x: int, y: int) -> int:
        vertex = self.next_free_vertex_id()
        self.vertices[vertex] = (x, y)
        return vertex

    def add_connection(self, connection: tuple[int, int]) -> None:
        self.connections.append(connection)
        self.edge_labels[connection] = self.next_free_edge_label()

    def remove_connection(self, connection: tuple[int, int]) -> None:
        self.connections.remove(connection)
        self.edge_labels.pop(connection, None)

    def remove_vertex(self, vertex: int) -> None:
        del self.vertices[vertex]
        self.edges[:] = [edge for edge in self.edges if vertex not in edge]
        self.arcs[:] = [arc for arc in self.arcs if vertex not in arc]
        for connection in list(self.edge_labels):
            if vertex in connection:
                del self.edge_labels[connection]

    def move_vertex(self, vertex: int, x: int, y: int) -> None:
        self.vertices[vertex] = (x, y)

    def clear_connections(self) -> None:
        self.edges.clear()
        self.arcs.clear()
        self.edge_labels.clear()

    def set_directed(self, directed: bool) -> None:
        self.clear_connections()
        self.directed = bool(directed)

    def vertex_at(self, x: int, y: int, radius: int) -> int | None:
        for vertex, (vx, vy) in self.vertices.items():
            if (x - vx) ** 2 + (y - vy) ** 2 <= radius**2:
                return vertex
        return None

    def get_adjacency_matrix(self) -> tuple[list[int], list[list[int]]]:
        nodes = sorted(self.vertices)
        index = {vertex: i for i, vertex in enumerate(nodes)}
        matrix = [[0] * len(nodes) for _ in nodes]

        for a, b in self.connections:
            i, j = index[a], index[b]
            matrix[i][j] = 1

            if not self.directed:
                matrix[j][i] = 1

        return nodes, matrix

    def get_incidence_matrix(
        self,
    ) -> tuple[list[int], list[str], list[list[int]]]:
        nodes = sorted(self.vertices)
        connections = self.connections
        labels = [self.edge_labels.get(connection, "") for connection in connections]
        matrix = []

        for vertex in nodes:
            row = []

            for a, b in connections:
                if self.directed:
                    if vertex == a:
                        row.append(1)
                    elif vertex == b:
                        row.append(-1)
                    else:
                        row.append(0)
                else:
                    row.append(1 if vertex == a or vertex == b else 0)

            matrix.append(row)

        return nodes, labels, matrix

    def degrees(self) -> dict[int, int] | tuple[dict[int, int], dict[int, int]]:
        """Return vertex degrees.

        For an undirected graph a single dict is returned. For a directed graph
        a pair ``(in_degrees, out_degrees)`` is returned.
        """
        if self.directed:
            in_degrees = {vertex: 0 for vertex in self.vertices}
            out_degrees = {vertex: 0 for vertex in self.vertices}

            for a, b in self.arcs:
                out_degrees[a] += 1
                in_degrees[b] += 1

            return in_degrees, out_degrees

        degrees = {vertex: 0 for vertex in self.vertices}

        for a, b in self.edges:
            degrees[a] += 1
            degrees[b] += 1

        return degrees
