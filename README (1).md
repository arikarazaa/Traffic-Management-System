# 🚦 Intelligent Traffic Management System

A graph-based desktop application for modelling road networks, visualising routes, and computing optimal paths using the **A\* algorithm**.

---

## Features

| Feature | Description |
|---|---|
| Network generation | Random weighted undirected graphs with configurable node/edge counts |
| Shortest-path routing | A\* algorithm with stable visual highlighting |
| Connectivity check | Instant check whether two nodes are reachable |
| Live statistics | Component count, average degree, connectivity status |
| Dark-themed GUI | Clean Tkinter + Matplotlib interface |

---

## Project Structure

```
traffic_management/
├── main.py               ← entry point
├── requirements.txt
├── core/
│   ├── __init__.py
│   ├── network_utils.py  ← graph generation & connectivity
│   └── routing.py        ← A* shortest-path algorithm
└── gui/
    ├── __init__.py
    └── app.py            ← Tkinter application
```

---

## Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/your-username/traffic-management.git
cd traffic-management
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

> **Python 3.10+** is required (uses `X | Y` union type hints).

### 3. Run
```bash
python main.py
```

---

## Usage

1. **Set** the number of intersections (nodes) and roads (edges).
2. Click **Generate Network** — a random weighted graph appears.
3. Enter a **Start** and **End** node number (0-indexed).
4. Click **Find Shortest Route** to highlight the optimal path in red.
5. Click **Check Connectivity** to verify whether two nodes can reach each other.
6. Click **Reset / Clear** to start over.

---

## Algorithm

Routing uses NetworkX's `astar_path` with an admissible heuristic `|u − v|` (works well for integer node labels). Edge weights represent road distances/costs (randomly assigned 1–20 on generation).

---

## License

MIT
