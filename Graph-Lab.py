import tkinter as tk

from graph_lab.app import GraphLabApp


def main() -> None:
    root = tk.Tk()
    GraphLabApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
