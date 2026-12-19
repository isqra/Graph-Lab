"""Windows displaying adjacency and incidence matrices."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .app import GraphLabApp


def show_adjacency_matrix(app: GraphLabApp) -> None:
    window = tk.Toplevel(app.root)
    window.title("Матрица смежности")
    window.geometry("555x444")

    table_frame = tk.Frame(window)
    table_frame.pack(fill="both", expand=True)

    def refresh() -> None:
        for widget in table_frame.winfo_children():
            widget.destroy()
        nodes, matrix = app.graph.get_adjacency_matrix()

        table = ttk.Treeview(
            table_frame,
            columns=[str(v) for v in nodes],
            show="headings",
        )

        for vertex in nodes:
            table.heading(str(vertex), text=str(vertex))
            table.column(str(vertex), width=45, anchor="center")
        table.pack(fill="both", expand=True)
        for i, vertex in enumerate(nodes):
            table.insert("", "end", iid=str(vertex), values=matrix[i])

        def select_cell(event: tk.Event) -> None:
            row_id = table.identify_row(event.y)
            col_id = table.identify_column(event.x)

            if not row_id or not col_id:
                return

            column = int(col_id[1:]) - 1
            if column < 0 or column >= len(nodes):
                return
            first = int(row_id)
            second = nodes[column]
            i = nodes.index(first)

            if first == second or matrix[i][column] == 0:
                app.highlighted_connection = None
            elif app.graph.directed:
                app.highlighted_connection = (first, second)
            else:
                app.highlighted_connection = tuple(sorted((first, second)))

            app.redraw()

        table.bind("<ButtonRelease-1>", select_cell)

    refresh()


def show_incidence_matrix(app: GraphLabApp) -> None:
    window = tk.Toplevel(app.root)
    window.title("Матрица инцидентности")
    window.geometry("555x444")

    nodes, labels, matrix = app.graph.get_incidence_matrix()

    columns = ["Вершина"] + labels

    table = ttk.Treeview(
        window,
        columns=columns,
        show="headings",
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=65, anchor="center")

    for i, vertex in enumerate(nodes):
        table.insert(
            "",
            "end",
            values=[vertex] + matrix[i],
        )

    table.pack(fill="both", expand=True)
