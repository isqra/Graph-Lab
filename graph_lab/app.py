"""Tkinter application and event handling for Graph-Lab."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from .matrix_view import show_adjacency_matrix, show_incidence_matrix
from .model import (
    DIRECTED,
    MAX_CONNECTIONS,
    MAX_VERTICES,
    UNDIRECTED,
    Graph,
)
from .renderer import draw_graph


class GraphLabApp:
    """Build the editor UI and translate user actions into graph changes."""

    RADIUS = 20

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.graph = Graph()
        self.radius = self.RADIUS

        self.selected: int | None = None
        self.dragging: int | None = None
        self.highlighted_connection: tuple[int, int] | None = None
        self.mode = "add"
        self.graph_type = UNDIRECTED

        self.root.title("Построение графа")
        self.root.geometry("850x650")

        self._build_ui()
        self._bind_events()

        self.redraw()
        self.update()

    # ---------------- ИНТЕРФЕЙС ----------------

    def _build_ui(self) -> None:
        self.top = tk.Frame(self.root)
        self.top.pack(fill="x", padx=10, pady=5)

        tk.Label(self.top, text="Тип графа:").pack(side="left")

        self.graph_type_var = tk.StringVar(value=self.graph_type)
        self.type_menu = tk.OptionMenu(
            self.top,
            self.graph_type_var,
            UNDIRECTED,
            DIRECTED,
            command=self.change_graph_type,
        )
        self.type_menu.pack(side="left", padx=5)

        self.canvas = tk.Canvas(self.root, bg="white")
        self.canvas.pack(fill="both", expand=True)

        self.info = tk.Label(
            self.root,
            justify="left",
            anchor="w",
            font=("Arial", 10),
        )
        self.info.pack(fill="x", padx=10, pady=5)

        self.status = tk.Label(self.root, text="Режим: Добавить вершины")
        self.status.pack(fill="x", pady=3)

        self.buttons = tk.Frame(self.root)
        self.buttons.pack(fill="x", pady=5)

        for text, value in [
            ("Добавить вершины", "add"),
            ("Соединить рёбра", "edge"),
            ("Перемещать вершины", "move"),
            ("Удалить ребро", "delete_edge"),
            ("Удалить вершину", "delete_vertex"),
        ]:
            tk.Button(
                self.buttons,
                text=text,
                command=lambda mode=value: self.set_mode(mode),
            ).pack(side="left", padx=3)

        self.matrix_buttons = tk.Frame(self.root)
        self.matrix_buttons.pack(fill="x", pady=5)

        tk.Button(
            self.matrix_buttons,
            text="Матрица смежности",
            command=lambda: show_adjacency_matrix(self),
        ).pack(side="left", padx=5)

        tk.Button(
            self.matrix_buttons,
            text="Матрица инцидентности",
            command=lambda: show_incidence_matrix(self),
        ).pack(side="left", padx=5)

    def _bind_events(self) -> None:
        self.canvas.bind("<Button-1>", self.click)
        self.canvas.bind("<B1-Motion>", self.move_vertex)
        self.canvas.bind("<ButtonRelease-1>", self.release)

    # ---------------- СОСТОЯНИЕ И ОТРИСОВКА ----------------

    def is_directed(self) -> bool:
        return self.graph.directed

    def vertex_at(self, x: int, y: int) -> int | None:
        return self.graph.vertex_at(x, y, self.radius)

    def change_graph_type(self, new_type: str) -> None:
        """Меняет тип графа, не удаляя вершины."""
        if new_type == self.graph_type:
            return

        if self.graph.edges or self.graph.arcs:
            answer = messagebox.askyesno(
                "Смена типа графа",
                "При смене типа графа все существующие связи "
                "будут удалены. \n\nПродолжить?",
            )
            if not answer:
                self.graph_type_var.set(self.graph_type)
                return

        self.highlighted_connection = None
        self.graph_type = new_type
        self.graph.set_directed(new_type == DIRECTED)
        self.selected = None
        self.dragging = None

        self.set_mode("add")

    def redraw(self) -> None:
        draw_graph(
            self.canvas,
            self.graph,
            self.radius,
            self.selected,
            self.highlighted_connection,
        )

    def update(self) -> None:
        if self.is_directed():
            in_degrees, out_degrees = self.graph.degrees()

            total_in = sum(in_degrees.values())
            total_out = sum(out_degrees.values())

            self.info.config(
                text=(
                    f"Тип: Ориентированный граф\n"
                    f"Вершин: {len(self.graph.vertices)}/{MAX_VERTICES} | "
                    f"Рёбер: {len(self.graph.edges)}/{MAX_CONNECTIONS} | "
                    f"Дуг: {len(self.graph.arcs)}/{MAX_CONNECTIONS}\n"
                    f"Полустепени захода: {in_degrees}\n"
                    f"Полустепени исхода: {out_degrees}\n"
                    f"Сумма полустепеней захода: {total_in}\n"
                    f"Сумма полустепеней исхода: {total_out}\n"
                    f"Количество дуг: {len(self.graph.arcs)}\n"
                    f"Проверка: "
                    f"{'ВЕРНА' if total_in == total_out == len(self.graph.arcs) else 'ОШИБКА'}"
                )
            )

        else:
            degrees = self.graph.degrees()

            total = sum(degrees.values())

            self.info.config(
                text=(
                    f"Тип: Неориентированный граф\n"
                    f"Вершин: {len(self.graph.vertices)}/{MAX_VERTICES} | "
                    f"Рёбер: {len(self.graph.edges)}/{MAX_CONNECTIONS} | "
                    f"Дуг: {len(self.graph.arcs)}/{MAX_CONNECTIONS}\n"
                    f"Степени вершин: {degrees}\n"
                    f"Сумма степеней: {total}\n"
                    f"2 × количество рёбер: {2 * len(self.graph.edges)}\n"
                    f"Лемма о рукопожатиях: "
                    f"{'ВЕРНА' if total == 2 * len(self.graph.edges) else 'ОШИБКА'}"
                )
            )

    def set_mode(self, new_mode: str) -> None:
        self.mode = new_mode
        self.selected = None
        self.dragging = None

        if self.mode == "add":
            name = "Добавление вершин"
        elif self.mode == "edge":
            name = (
                "Добавление дуг"
                if self.is_directed()
                else "Добавление рёбер"
            )
        elif self.mode == "move":
            name = "Перемещение вершин"
        elif self.mode == "delete_edge":
            name = (
                "Удаление дуг"
                if self.is_directed()
                else "Удаление рёбер"
            )
        else:
            name = "Удаление вершин"

        self.status.config(text="Режим: " + name)

        self.redraw()
        self.update()

    # ---------------- ОБРАБОТКА МЫШИ ----------------

    def click(self, event: tk.Event) -> None:
        vertex = self.vertex_at(event.x, event.y)

        # Добавление вершин
        if self.mode == "add":
            if vertex is not None:
                return

            if len(self.graph.vertices) >= MAX_VERTICES:
                messagebox.showwarning("Ошибка", "Максимум 100 вершин!")
                return

            x, y = event.x, event.y

            for vx, vy in self.graph.vertices.values():
                if (x - vx) ** 2 + (y - vy) ** 2 < (2 * self.radius + 5) ** 2:
                    messagebox.showinfo("Граф", "Вершины слишком близко!")
                    return

            self.graph.add_vertex(x, y)

            self.redraw()
            self.update()
            return

        if vertex is None:
            self.selected = None
            self.redraw()
            return

        # Добавление рёбер или дуг
        if self.mode == "edge":
            if self.selected is None:
                self.selected = vertex

            elif self.selected == vertex:
                self.selected = None

            else:
                connection = self.graph.connection_between(self.selected, vertex)
                connections = self.graph.connections

                if connection in connections:
                    messagebox.showinfo("Граф", "Такая связь уже существует!")
                elif len(connections) >= MAX_CONNECTIONS:
                    messagebox.showwarning("Ошибка", "Максимум 500 связей!")
                else:
                    self.graph.add_connection(connection)

                self.selected = None

            self.redraw()
            self.update()
            return

        # Удаление рёбер или дуг
        if self.mode == "delete_edge":
            if self.selected is None:
                self.selected = vertex

            elif self.selected == vertex:
                self.selected = None

            else:
                connection = self.graph.connection_between(self.selected, vertex)
                connections = self.graph.connections

                if connection in connections:
                    self.graph.remove_connection(connection)
                    if self.highlighted_connection == connection:
                        self.highlighted_connection = None
                else:
                    messagebox.showinfo("Граф", "Такая связь не существует!")

                self.selected = None

            self.redraw()
            self.update()
            return

        # Удаление вершины и связанных с ней рёбер/дуг
        if self.mode == "delete_vertex":
            self.graph.remove_vertex(vertex)

            if (
                self.highlighted_connection is not None
                and vertex in self.highlighted_connection
            ):
                self.highlighted_connection = None

            self.selected = None
            self.redraw()
            self.update()
            return

        # Перемещение вершины
        if self.mode == "move":
            self.dragging = vertex
            self.selected = vertex
            self.redraw()

    def move_vertex(self, event: tk.Event) -> None:
        if self.mode != "move" or self.dragging is None:
            return

        x, y = event.x, event.y

        for vertex, (vx, vy) in self.graph.vertices.items():
            if vertex == self.dragging:
                continue

            distance_squared = (x - vx) ** 2 + (y - vy) ** 2

            if distance_squared < (2 * self.radius + 5) ** 2:
                return

        self.graph.move_vertex(self.dragging, x, y)
        self.redraw()

    def release(self, event: tk.Event) -> None:
        self.dragging = None
        self.update()
