"""
gui/app.py
Main Tkinter application window for the Intelligent Traffic Management System.
"""

import tkinter as tk
from tkinter import ttk, messagebox

import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import networkx as nx

from core import (
    generate_network,
    check_connectivity,
    get_graph_stats,
    find_shortest_path,
)


# ── Colour palette ────────────────────────────────────────────────────────────
BG_DARK   = "#0f1117"
BG_PANEL  = "#1a1d27"
BG_CARD   = "#22263a"
ACCENT    = "#4f8ef7"
ACCENT2   = "#f75f4f"
TEXT_PRI  = "#e8eaf0"
TEXT_SEC  = "#7a7f99"
SUCCESS   = "#43d98f"
WARNING   = "#f7c948"
BORDER    = "#2e3250"


class TrafficApp:
    """Main application class."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.graph: nx.Graph | None = None
        self.pos: dict | None = None          # cached layout — avoids jumpy redraws
        self._configure_root()
        self._build_ui()

    # ── Root window ───────────────────────────────────────────────────────────

    def _configure_root(self) -> None:
        self.root.title("Intelligent Traffic Management System")
        self.root.geometry("1200x720")
        self.root.resizable(True, True)
        self.root.configure(bg=BG_DARK)
        self.root.columnconfigure(0, weight=3)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        self._build_header()
        self._build_graph_panel()
        self._build_control_panel()
        self._build_status_bar()

    def _build_header(self) -> None:
        header = tk.Frame(self.root, bg=BG_PANEL, height=52)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.columnconfigure(0, weight=1)

        tk.Label(
            header,
            text="🚦  Intelligent Traffic Management System",
            font=("Courier New", 15, "bold"),
            fg=ACCENT,
            bg=BG_PANEL,
        ).grid(row=0, column=0, padx=20, pady=12, sticky="w")

        tk.Label(
            header,
            text="Graph-based Route Optimisation",
            font=("Courier New", 9),
            fg=TEXT_SEC,
            bg=BG_PANEL,
        ).grid(row=0, column=1, padx=20, pady=12, sticky="e")

    def _build_graph_panel(self) -> None:
        """Left side — matplotlib canvas."""
        frame = tk.Frame(self.root, bg=BG_DARK)
        frame.grid(row=1, column=0, sticky="nsew", padx=(12, 6), pady=12)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.figure = plt.Figure(figsize=(7, 6), facecolor=BG_DARK)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor(BG_CARD)
        self.figure.subplots_adjust(left=0.02, right=0.98, top=0.95, bottom=0.02)

        self.canvas = FigureCanvasTkAgg(self.figure, master=frame)
        self.canvas.get_tk_widget().configure(bg=BG_DARK, highlightthickness=0)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        self._draw_empty_state()

    def _build_control_panel(self) -> None:
        """Right side — scrollable control panel."""
        outer = tk.Frame(self.root, bg=BG_PANEL, width=300)
        outer.grid(row=1, column=1, sticky="nsew", padx=(6, 12), pady=12)
        outer.columnconfigure(0, weight=1)

        # ── Network generation ─────────────────────────────────────────────
        self._section(outer, "⚙  Network Setup", 0)

        self.entry_nodes = self._labeled_entry(outer, "Intersections (nodes)", "8", 1)
        self.entry_edges = self._labeled_entry(outer, "Roads (edges)", "12", 2)

        self._action_button(outer, "Generate Network", self._generate_graph, ACCENT, 3)

        # ── Stats card ─────────────────────────────────────────────────────
        self._section(outer, "📊  Network Stats", 4)
        self.stats_var = tk.StringVar(value="—  generate a network first")
        stats_lbl = tk.Label(
            outer,
            textvariable=self.stats_var,
            font=("Courier New", 9),
            fg=TEXT_SEC,
            bg=BG_CARD,
            justify="left",
            wraplength=260,
            padx=10,
            pady=8,
        )
        stats_lbl.grid(row=5, column=0, sticky="ew", padx=10, pady=(0, 8))

        # ── Routing ────────────────────────────────────────────────────────
        self._section(outer, "🔍  Route Finder", 6)
        self.entry_start = self._labeled_entry(outer, "Start node", "0", 7)
        self.entry_end   = self._labeled_entry(outer, "End node",   "5", 8)

        self._action_button(outer, "Find Shortest Route", self._find_route, SUCCESS, 9)
        self._action_button(outer, "Check Connectivity",  self._check_connectivity, WARNING, 10)

        # ── Result card ────────────────────────────────────────────────────
        self._section(outer, "📋  Result", 11)
        self.result_var = tk.StringVar(value="No result yet.")
        result_lbl = tk.Label(
            outer,
            textvariable=self.result_var,
            font=("Courier New", 9),
            fg=TEXT_PRI,
            bg=BG_CARD,
            justify="left",
            wraplength=260,
            padx=10,
            pady=8,
        )
        result_lbl.grid(row=12, column=0, sticky="ew", padx=10, pady=(0, 8))

        # ── Utility ────────────────────────────────────────────────────────
        self._section(outer, "🛠  Utilities", 13)
        self._action_button(outer, "Reset / Clear", self._reset, ACCENT2, 14)

    def _build_status_bar(self) -> None:
        self.status_var = tk.StringVar(value="Ready.")
        bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Courier New", 8),
            fg=TEXT_SEC,
            bg=BG_PANEL,
            anchor="w",
            padx=12,
        )
        bar.grid(row=2, column=0, columnspan=2, sticky="ew", ipady=4)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _section(self, parent: tk.Frame, title: str, row: int) -> None:
        tk.Label(
            parent,
            text=title,
            font=("Courier New", 10, "bold"),
            fg=ACCENT,
            bg=BG_PANEL,
            anchor="w",
        ).grid(row=row, column=0, sticky="ew", padx=10, pady=(14, 2))

    def _labeled_entry(
        self, parent: tk.Frame, label: str, default: str, row: int
    ) -> tk.Entry:
        tk.Label(
            parent,
            text=label,
            font=("Courier New", 9),
            fg=TEXT_SEC,
            bg=BG_PANEL,
            anchor="w",
        ).grid(row=row, column=0, sticky="ew", padx=10, pady=(2, 0))

        var = tk.StringVar(value=default)
        entry = tk.Entry(
            parent,
            textvariable=var,
            font=("Courier New", 10),
            bg=BG_CARD,
            fg=TEXT_PRI,
            insertbackground=TEXT_PRI,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
        )
        entry.grid(row=row, column=0, sticky="ew", padx=10, pady=(18, 0))
        return entry

    def _action_button(
        self,
        parent: tk.Frame,
        text: str,
        command,
        color: str,
        row: int,
    ) -> None:
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Courier New", 10, "bold"),
            fg=BG_DARK,
            bg=color,
            activebackground=color,
            activeforeground=BG_DARK,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=8,
            pady=6,
        )
        btn.grid(row=row, column=0, sticky="ew", padx=10, pady=(6, 0))

    def _set_status(self, msg: str) -> None:
        self.status_var.set(msg)
        self.root.update_idletasks()

    # ── Actions ───────────────────────────────────────────────────────────────

    def _generate_graph(self) -> None:
        try:
            nodes = int(self.entry_nodes.get())
            edges = int(self.entry_edges.get())
            self.graph = generate_network(nodes, edges)
            self.pos = None          # reset cached layout
            stats = get_graph_stats(self.graph)
            self.stats_var.set(
                f"Nodes       : {stats['nodes']}\n"
                f"Edges       : {stats['edges']}\n"
                f"Components  : {stats['connected_components']}\n"
                f"Connected   : {'Yes ✓' if stats['is_connected'] else 'No ✗'}\n"
                f"Avg degree  : {stats['avg_degree']}"
            )
            self.result_var.set("Network generated. Pick start/end nodes.")
            self._draw_graph()
            self._set_status(f"Network generated — {nodes} nodes, {edges} edges.")
        except ValueError as exc:
            messagebox.showerror("Input Error", str(exc))
        except Exception as exc:
            messagebox.showerror("Error", f"Unexpected error: {exc}")

    def _find_route(self) -> None:
        if not self._require_graph():
            return
        try:
            start = int(self.entry_start.get())
            end   = int(self.entry_end.get())
            path, cost = find_shortest_path(self.graph, start, end)

            if path:
                self._draw_graph(path=path)
                self.result_var.set(
                    f"Path  : {' → '.join(map(str, path))}\n"
                    f"Cost  : {cost}"
                )
                self._set_status(f"Shortest path found — cost {cost}.")
            else:
                self.result_var.set(f"No path from {start} to {end}.")
                messagebox.showinfo("No Path", f"No path exists between {start} and {end}.")
                self._set_status("No path found.")
        except nx.NodeNotFound as exc:
            messagebox.showerror("Node Error", str(exc))
        except ValueError:
            messagebox.showerror("Input Error", "Start and End must be integers.")
        except Exception as exc:
            messagebox.showerror("Error", f"Unexpected error: {exc}")

    def _check_connectivity(self) -> None:
        if not self._require_graph():
            return
        try:
            start = int(self.entry_start.get())
            end   = int(self.entry_end.get())
            connected = check_connectivity(self.graph, start, end)
            status = "CONNECTED ✓" if connected else "NOT connected ✗"
            colour = SUCCESS if connected else ACCENT2
            self.result_var.set(f"Nodes {start} and {end} are\n{status}")
            self._set_status(f"Connectivity check: {status}")
            messagebox.showinfo("Connectivity", f"Nodes {start} and {end} are {status}")
        except nx.NodeNotFound as exc:
            messagebox.showerror("Node Error", str(exc))
        except ValueError:
            messagebox.showerror("Input Error", "Start and End must be integers.")
        except Exception as exc:
            messagebox.showerror("Error", f"Unexpected error: {exc}")

    def _reset(self) -> None:
        self.graph = None
        self.pos   = None
        self.stats_var.set("—  generate a network first")
        self.result_var.set("No result yet.")
        self._draw_empty_state()
        self._set_status("Reset.")

    def _require_graph(self) -> bool:
        if self.graph is None:
            messagebox.showwarning("No Network", "Please generate a network first.")
            return False
        return True

    # ── Drawing ───────────────────────────────────────────────────────────────

    def _draw_empty_state(self) -> None:
        self.ax.clear()
        self.ax.set_facecolor(BG_CARD)
        self.ax.text(
            0.5, 0.5,
            "Generate a network to begin",
            ha="center", va="center",
            fontsize=13,
            color=TEXT_SEC,
            transform=self.ax.transAxes,
        )
        self.ax.axis("off")
        self.canvas.draw()

    def _draw_graph(self, path: list[int] | None = None) -> None:
        self.ax.clear()
        self.ax.set_facecolor(BG_CARD)
        self.ax.axis("off")

        # Stable layout — only recompute when graph changes
        if self.pos is None:
            self.pos = nx.spring_layout(self.graph, seed=42)

        # Nodes
        nx.draw_networkx_nodes(
            self.graph, self.pos, ax=self.ax,
            node_color=ACCENT, node_size=600, alpha=0.9,
        )
        nx.draw_networkx_labels(
            self.graph, self.pos, ax=self.ax,
            font_color=BG_DARK, font_size=9, font_weight="bold",
        )

        # Edges
        nx.draw_networkx_edges(
            self.graph, self.pos, ax=self.ax,
            edge_color=BORDER, width=1.5, alpha=0.8, arrows=False,
        )
        edge_labels = nx.get_edge_attributes(self.graph, "weight")
        nx.draw_networkx_edge_labels(
            self.graph, self.pos, edge_labels=edge_labels, ax=self.ax,
            font_color=TEXT_SEC, font_size=7,
        )

        # Highlight path
        if path:
            path_edges = list(zip(path, path[1:]))
            # Highlight path nodes
            nx.draw_networkx_nodes(
                self.graph, self.pos, nodelist=path, ax=self.ax,
                node_color=SUCCESS, node_size=700, alpha=1.0,
            )
            # Highlight start & end distinctly
            nx.draw_networkx_nodes(
                self.graph, self.pos, nodelist=[path[0], path[-1]], ax=self.ax,
                node_color=WARNING, node_size=800, alpha=1.0,
            )
            nx.draw_networkx_edges(
                self.graph, self.pos, edgelist=path_edges, ax=self.ax,
                edge_color=ACCENT2, width=4, alpha=1.0, arrows=False,
            )

        self.ax.set_title("Traffic Network", color=TEXT_PRI, fontsize=11, pad=8)
        self.figure.tight_layout(pad=0.5)
        self.canvas.draw()
