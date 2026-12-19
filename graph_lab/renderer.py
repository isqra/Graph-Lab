"""Canvas rendering for Graph-Lab."""

from __future__ import annotations

import math
import tkinter as tk

from .model import Graph


def draw_graph(
    canvas: tk.Canvas,
    graph: Graph,
    radius: int,
    selected: int | None,
    highlighted_connection: tuple[int, int] | None,
) -> None:
    """Redraw vertices, connections and edge labels on the canvas."""
    canvas.delete("all")

    directed = graph.directed

    for connection in graph.connections:
        a, b = connection
        x1, y1 = graph.vertices[a]
        x2, y2 = graph.vertices[b]

        dx = x2 - x1
        dy = y2 - y1
        length = math.hypot(dx, dy)

        if length == 0:
            continue

        ux = dx / length
        uy = dy / length

        start_x = x1 + ux * radius
        start_y = y1 + uy * radius

        is_highlighted = connection == highlighted_connection
        color = "red" if is_highlighted else "black"
        width = 4 if is_highlighted else 2

        if directed:
            end_x = x2 - ux * (radius + 5)
            end_y = y2 - uy * (radius + 5)
            canvas.create_line(
                start_x,
                start_y,
                end_x,
                end_y,
                width=width,
                fill=color,
                arrow=tk.LAST,
                arrowshape=(12, 15, 5),
            )
        else:
            end_x = x2 - ux * radius
            end_y = y2 - uy * radius
            canvas.create_line(
                start_x,
                start_y,
                end_x,
                end_y,
                width=width,
                fill=color,
            )

        # Подпись ребра/дуги у середины линии
        label = graph.edge_labels.get(connection)
        if label:
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            canvas.create_text(
                mid_x,
                mid_y - 10,
                text=label,
                fill="darkgreen",
                font=("Arial", 9, "bold"),
            )

    for vertex, (x, y) in graph.vertices.items():
        color = "orange" if vertex == selected else "lightblue"
        canvas.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=color,
            outline="black",
            width=2,
        )
        canvas.create_text(
            x,
            y,
            text=str(vertex),
            font=("Arial", 10),
        )
