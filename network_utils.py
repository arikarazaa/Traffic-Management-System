"""
core/network_utils.py
Handles graph generation and connectivity checks.
"""

import networkx as nx
import random


def generate_network(num_nodes: int, num_edges: int) -> nx.Graph:
    """
    Generate a random undirected weighted graph.

    Args:
        num_nodes: Number of intersections (nodes).
        num_edges:  Number of roads (edges).

    Returns:
        A NetworkX Graph with integer 'weight' attributes on every edge.

    Raises:
        ValueError: If inputs are out of acceptable range.
    """
    if num_nodes < 2:
        raise ValueError("Need at least 2 nodes.")

    max_possible_edges = num_nodes * (num_nodes - 1) // 2
    if num_edges < 1:
        raise ValueError("Need at least 1 edge.")
    if num_edges > max_possible_edges:
        raise ValueError(
            f"Too many edges. Maximum for {num_nodes} nodes is {max_possible_edges}."
        )

    # gnm_random_graph may occasionally produce disconnected graphs — that's
    # intentional so the user can observe connectivity checks.
    G = nx.gnm_random_graph(num_nodes, num_edges, seed=None)

    for u, v in G.edges():
        G.edges[u, v]["weight"] = random.randint(1, 20)

    return G


def check_connectivity(G: nx.Graph, node1: int, node2: int) -> bool:
    """
    Return True if node1 and node2 are connected in G.

    Raises:
        nx.NodeNotFound: If either node does not exist in the graph.
    """
    if node1 not in G.nodes:
        raise nx.NodeNotFound(f"Node {node1} is not in the graph.")
    if node2 not in G.nodes:
        raise nx.NodeNotFound(f"Node {node2} is not in the graph.")

    return nx.has_path(G, node1, node2)


def get_graph_stats(G: nx.Graph) -> dict:
    """Return basic statistics about the graph."""
    return {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "connected_components": nx.number_connected_components(G),
        "is_connected": nx.is_connected(G),
        "avg_degree": round(sum(d for _, d in G.degree()) / G.number_of_nodes(), 2)
        if G.number_of_nodes() > 0
        else 0,
    }
