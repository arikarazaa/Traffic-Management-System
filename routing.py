"""
core/routing.py
Shortest-path and routing algorithms for the traffic network.
"""

import networkx as nx


def _heuristic(u: int, v: int) -> float:
    """
    Simple admissible heuristic for A*.
    Works well when nodes are labelled with consecutive integers.
    """
    return abs(u - v)


def find_shortest_path(
    G: nx.Graph, start: int, goal: int
) -> tuple[list[int] | None, float]:
    """
    Find the lowest-cost path from *start* to *goal* using A*.

    Args:
        G:     Weighted undirected graph.
        start: Source node id.
        goal:  Destination node id.

    Returns:
        (path, total_cost) where path is an ordered list of node ids,
        or (None, inf) when no path exists.

    Raises:
        nx.NodeNotFound: If start or goal are not present in G.
    """
    if start not in G.nodes:
        raise nx.NodeNotFound(f"Start node {start} is not in the graph.")
    if goal not in G.nodes:
        raise nx.NodeNotFound(f"Goal node {goal} is not in the graph.")

    try:
        path = nx.astar_path(G, start, goal, heuristic=_heuristic, weight="weight")
        cost = nx.path_weight(G, path, weight="weight")
        return path, cost
    except nx.NetworkXNoPath:
        return None, float("inf")


def find_all_simple_paths(
    G: nx.Graph, start: int, goal: int, cutoff: int = 10
) -> list[list[int]]:
    """
    Return all simple paths between start and goal up to *cutoff* length.
    Useful for comparison / debugging.
    """
    if start not in G.nodes or goal not in G.nodes:
        return []
    return list(nx.all_simple_paths(G, start, goal, cutoff=cutoff))
