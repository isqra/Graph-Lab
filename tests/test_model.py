import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from graph_lab.model import (  # noqa: E402
    DIRECTED,
    MAX_CONNECTIONS,
    MAX_VERTICES,
    UNDIRECTED,
    Graph,
)


class GraphModelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = Graph()

    def add_demo_vertices(self) -> None:
        self.assertEqual(self.graph.add_vertex(100, 100), 1)
        self.assertEqual(self.graph.add_vertex(300, 100), 2)
        self.assertEqual(self.graph.add_vertex(200, 250), 3)

    def connect(self, first: int, second: int) -> tuple[int, int]:
        connection = self.graph.connection_between(first, second)
        self.graph.add_connection(connection)
        return connection

    def test_initial_state(self) -> None:
        self.assertFalse(self.graph.directed)
        self.assertEqual(self.graph.vertices, {})
        self.assertEqual(self.graph.edges, [])
        self.assertEqual(self.graph.arcs, [])
        self.assertEqual(self.graph.edge_labels, {})
        self.assertIs(self.graph.connections, self.graph.edges)

    def test_constants(self) -> None:
        self.assertEqual(UNDIRECTED, "Неориентированный")
        self.assertEqual(DIRECTED, "Ориентированный")
        self.assertEqual(MAX_VERTICES, 100)
        self.assertEqual(MAX_CONNECTIONS, 500)

    def test_add_vertex_assigns_ids_and_reuses_gaps(self) -> None:
        self.add_demo_vertices()
        self.graph.remove_vertex(1)
        self.assertEqual(self.graph.add_vertex(400, 400), 1)
        self.assertEqual(self.graph.vertices[1], (400, 400))

    def test_connection_between_depends_on_graph_type(self) -> None:
        self.assertEqual(self.graph.connection_between(2, 1), (1, 2))
        self.graph.set_directed(True)
        self.assertEqual(self.graph.connection_between(2, 1), (2, 1))

    def test_edge_labels_are_sequential_and_reused(self) -> None:
        self.add_demo_vertices()
        first = self.connect(1, 2)
        second = self.connect(2, 3)
        self.assertEqual(self.graph.edge_labels, {first: "e1", second: "e2"})

        self.graph.remove_connection(first)
        third = self.connect(1, 3)
        self.assertEqual(self.graph.edge_labels, {second: "e2", third: "e1"})

    def test_remove_vertex_removes_incident_edges_and_labels(self) -> None:
        self.add_demo_vertices()
        self.connect(1, 2)
        self.connect(2, 3)
        self.connect(1, 3)

        self.graph.remove_vertex(2)

        self.assertEqual(self.graph.vertices, {1: (100, 100), 3: (200, 250)})
        self.assertEqual(self.graph.edges, [(1, 3)])
        self.assertEqual(self.graph.edge_labels, {(1, 3): "e3"})

    def test_remove_vertex_removes_incident_arcs(self) -> None:
        self.add_demo_vertices()
        self.graph.set_directed(True)
        self.connect(1, 3)
        self.connect(2, 3)
        self.connect(1, 2)

        self.graph.remove_vertex(2)

        self.assertEqual(self.graph.arcs, [(1, 3)])
        self.assertEqual(self.graph.edge_labels, {(1, 3): "e1"})

    def test_set_directed_clears_connections_and_labels(self) -> None:
        self.add_demo_vertices()
        self.connect(1, 2)

        self.graph.set_directed(True)

        self.assertTrue(self.graph.directed)
        self.assertEqual(self.graph.edges, [])
        self.assertEqual(self.graph.arcs, [])
        self.assertEqual(self.graph.edge_labels, {})
        self.assertIs(self.graph.connections, self.graph.arcs)

    def test_adjacency_matrix_undirected(self) -> None:
        self.add_demo_vertices()
        self.connect(1, 2)
        self.connect(2, 3)

        nodes, matrix = self.graph.get_adjacency_matrix()

        self.assertEqual(nodes, [1, 2, 3])
        self.assertEqual(
            matrix,
            [
                [0, 1, 0],
                [1, 0, 1],
                [0, 1, 0],
            ],
        )

    def test_adjacency_matrix_directed(self) -> None:
        self.add_demo_vertices()
        self.graph.set_directed(True)
        self.connect(1, 2)
        self.connect(1, 3)

        nodes, matrix = self.graph.get_adjacency_matrix()

        self.assertEqual(nodes, [1, 2, 3])
        self.assertEqual(
            matrix,
            [
                [0, 1, 1],
                [0, 0, 0],
                [0, 0, 0],
            ],
        )

    def test_incidence_matrix_undirected(self) -> None:
        self.add_demo_vertices()
        self.connect(1, 2)
        self.connect(2, 3)

        nodes, labels, matrix = self.graph.get_incidence_matrix()

        self.assertEqual(nodes, [1, 2, 3])
        self.assertEqual(labels, ["e1", "e2"])
        self.assertEqual(
            matrix,
            [
                [1, 0],
                [1, 1],
                [0, 1],
            ],
        )

    def test_incidence_matrix_directed(self) -> None:
        self.add_demo_vertices()
        self.graph.set_directed(True)
        self.connect(1, 2)
        self.connect(2, 3)

        nodes, labels, matrix = self.graph.get_incidence_matrix()

        self.assertEqual(nodes, [1, 2, 3])
        self.assertEqual(labels, ["e1", "e2"])
        self.assertEqual(
            matrix,
            [
                [1, 0],
                [-1, 1],
                [0, -1],
            ],
        )

    def test_degrees_undirected(self) -> None:
        self.add_demo_vertices()
        self.connect(1, 2)
        self.connect(2, 3)

        self.assertEqual(self.graph.degrees(), {1: 1, 2: 2, 3: 1})

    def test_degrees_directed(self) -> None:
        self.add_demo_vertices()
        self.graph.set_directed(True)
        self.connect(1, 2)
        self.connect(1, 3)
        self.connect(2, 3)

        in_degrees, out_degrees = self.graph.degrees()

        self.assertEqual(in_degrees, {1: 0, 2: 1, 3: 2})
        self.assertEqual(out_degrees, {1: 2, 2: 1, 3: 0})

    def test_empty_matrices(self) -> None:
        nodes, matrix = self.graph.get_adjacency_matrix()
        self.assertEqual((nodes, matrix), ([], []))

        nodes, labels, incidence = self.graph.get_incidence_matrix()
        self.assertEqual((nodes, labels, incidence), ([], [], []))

    def test_vertex_at_respects_radius_boundary(self) -> None:
        self.add_demo_vertices()

        self.assertEqual(self.graph.vertex_at(100, 100, 20), 1)
        self.assertEqual(self.graph.vertex_at(100, 120, 20), 1)
        self.assertIsNone(self.graph.vertex_at(100, 121, 20))
        self.assertIsNone(self.graph.vertex_at(180, 100, 20))

    def test_move_vertex_updates_coordinates(self) -> None:
        self.add_demo_vertices()

        self.graph.move_vertex(2, 450, 220)

        self.assertEqual(self.graph.vertices[2], (450, 220))


if __name__ == "__main__":
    unittest.main()
