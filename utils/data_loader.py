"""
Data loading utilities for the Network Disruption Streamlit Dashboard.

Loads network graphs, arrest data, precomputed GA results, and baseline results.
All paths are relative to the streamlit-demo folder for GitHub portability.
"""

import streamlit as st
import networkx as nx
import pandas as pd
import numpy as np
from pathlib import Path
import ast
import random


def get_data_path():
    """Get the path to the data directory."""
    return Path(__file__).parent.parent / "data"


def fix_list_string(s):
    """
    Parse solution string from CSV to list of integers.
    Handles formats like "[61.]" or "[25. 18. 39.]" or "[18, 68, 47]"
    """
    if isinstance(s, list):
        return [int(x) for x in s]
    if isinstance(s, str):
        try:
            parsed = ast.literal_eval(s)
            if isinstance(parsed, list):
                return [int(x) for x in parsed]
            else:
                return [int(parsed)]
        except:
            # Fallback: manual parsing for numpy-style arrays
            s = s.strip('[]').replace('.', '').strip()
            if not s:
                return []
            return [int(float(x)) for x in s.split()]
    return []


@st.cache_data
def load_networks():
    """
    Load Meeting and PhoneCalls networks from GraphML files.
    Returns the FULL network (not just LCC) for visualization.
    Also creates index-to-nodeID mapping for GA solution conversion.

    Returns:
        dict: {network_name: {'graph': full_graph, 'node_count': int, 'index_to_node': dict}}
    """
    data_path = get_data_path()
    graph_dir = data_path / "graphs"

    networks = {}

    for network_name in ["Meeting", "PhoneCalls"]:
        graph_path = graph_dir / f"{network_name}.graphml"

        if not graph_path.exists():
            st.error(f"Graph file not found: {graph_path}")
            continue

        # Load full graph
        graph = nx.read_graphml(str(graph_path))

        # Convert node IDs to integers (GraphML may store as strings)
        mapping = {node: int(node) for node in graph.nodes()}
        graph = nx.relabel_nodes(graph, mapping)

        # Create index-to-nodeID mapping
        # GA solutions store indices (0, 1, 2, ...) that map to sorted node IDs
        sorted_nodes = sorted(graph.nodes())
        index_to_node = {i: node_id for i, node_id in enumerate(sorted_nodes)}

        networks[network_name] = {
            'graph': graph,
            'node_count': len(graph.nodes()),
            'index_to_node': index_to_node
        }

    return networks


@st.cache_data
def load_arrests():
    """
    Load arrested nodes from Montagna_Roles.csv.

    Returns:
        dict: {network_name: {'arrested_nodes': list, 'k_arrests': int}}
    """
    data_path = get_data_path()
    csv_path = data_path / "roles" / "Montagna_Roles.csv"

    if not csv_path.exists():
        st.error(f"Roles CSV not found: {csv_path}")
        return {}

    # Load CSV
    df = pd.read_csv(csv_path)

    # Filter for arrested individuals (Request column contains "arrested")
    arrested_df = df[df['Request'].str.contains('arrested', case=False, na=False)]

    # Extract node IDs: "N12" -> 12
    arrested_nodes = []
    for node_str in arrested_df['Node']:
        try:
            node_id = int(node_str.replace('N', ''))
            arrested_nodes.append(node_id)
        except:
            continue

    # Load networks to check node existence
    networks = load_networks()

    result = {}
    for network_name, network_data in networks.items():
        graph = network_data['graph']
        graph_nodes = set(graph.nodes())

        # Filter arrested nodes to those in the network
        arrested_in_network = [n for n in arrested_nodes if n in graph_nodes]

        result[network_name] = {
            'arrested_nodes': arrested_in_network,
            'k_arrests': len(arrested_in_network)
        }

    return result


@st.cache_data
def load_ga_results():
    """
    Load precomputed GA results (NSGA-II and WS-GA) - non-history files for Pareto plot.

    Returns:
        dict: {network_name: {method: {k: [solutions]}}}
        Each solution has: {'solution': [node_ids], 'rho': float, 'D': float}
    """
    data_path = get_data_path()
    ga_dir = data_path / "ga_results"
    networks = load_networks()

    if not ga_dir.exists():
        st.error(f"GA results directory not found: {ga_dir}")
        return {}

    results = {}

    # Load for each network
    for network_name in ["Meeting", "PhoneCalls"]:
        results[network_name] = {}
        index_to_node = networks[network_name]['index_to_node']

        # Load NSGA-II results
        nsga_file = ga_dir / f"GA_removal_{network_name}_nsga_3_{network_name}.csv"
        if nsga_file.exists():
            df_nsga = pd.read_csv(nsga_file)
            results[network_name]['NSGA-II'] = _process_ga_dataframe(df_nsga, index_to_node)

        # Load WS-GA results
        wsga_file = ga_dir / f"GA_removal_{network_name}_basic_multiga_3_{network_name}.csv"
        if wsga_file.exists():
            df_wsga = pd.read_csv(wsga_file)
            results[network_name]['WS-GA'] = _process_ga_dataframe(df_wsga, index_to_node)

    return results


@st.cache_data
def load_ga_history_results():
    """
    Load GA history results (many solutions per k) for random solution selection.

    Returns:
        dict: {network_name: {method: {k: [solutions]}}}
        Each solution has: {'solution': [node_ids], 'rho': float, 'D': float}
    """
    data_path = get_data_path()
    ga_dir = data_path / "ga_results"
    networks = load_networks()

    if not ga_dir.exists():
        return {}

    results = {}

    # Load for each network
    for network_name in ["Meeting", "PhoneCalls"]:
        results[network_name] = {}
        index_to_node = networks[network_name]['index_to_node']

        # Load NSGA-II history results
        nsga_file = ga_dir / f"GA_removal_history_{network_name}_nsga_3_{network_name}.csv"
        if nsga_file.exists():
            df_nsga = pd.read_csv(nsga_file)
            results[network_name]['NSGA-II'] = _process_ga_dataframe(df_nsga, index_to_node)

        # Load WS-GA history results
        wsga_file = ga_dir / f"GA_removal_history_{network_name}_basic_multiga_3_{network_name}.csv"
        if wsga_file.exists():
            df_wsga = pd.read_csv(wsga_file)
            results[network_name]['WS-GA'] = _process_ga_dataframe(df_wsga, index_to_node)

    return results


def _process_ga_dataframe(df, index_to_node):
    """
    Process GA results dataframe into structured format.
    Converts solution indices to actual node IDs using the mapping.

    Args:
        df: DataFrame with columns node_removal, solution, rho, spatial_distance
        index_to_node: Dict mapping index -> node_id

    Returns:
        dict: {k: [list of solutions]}
    """
    results_by_k = {}

    for _, row in df.iterrows():
        k = int(row['node_removal'])
        solution_indices = fix_list_string(row['solution'])

        # Convert indices to actual node IDs
        node_ids = [index_to_node[idx] for idx in solution_indices
                    if idx in index_to_node]

        solution_data = {
            'solution': node_ids,
            'rho': float(row['rho']),
            'D': float(row['spatial_distance'])
        }

        if k not in results_by_k:
            results_by_k[k] = []

        results_by_k[k].append(solution_data)

    return results_by_k


@st.cache_data
def load_baseline_results():
    """
    Load precomputed baseline (betweenness) results for Pareto visualization.

    Returns:
        dict: {network_name: {'Betweenness': {k: {'rho': float, 'D': float, 'removed_nodes': list}}}}
    """
    data_path = get_data_path()
    baseline_dir = data_path / "baseline_results"

    results = {}

    for network_name in ["Meeting", "PhoneCalls"]:
        results[network_name] = {'Betweenness': {}}

        # Load betweenness results for rho
        rho_file = baseline_dir / "rho" / f"df_Sequential_{network_name}_Unweighted_rho.csv"
        dist_file = baseline_dir / "spatial_distance" / f"df_Sequential_{network_name}_Unweighted_spatial_distance.csv"

        if rho_file.exists() and dist_file.exists():
            df_rho = pd.read_csv(rho_file)
            df_dist = pd.read_csv(dist_file)

            if 'Betweenness' in df_rho.columns and 'Betweenness' in df_dist.columns:
                for idx in range(len(df_rho)):
                    k = int(df_rho['No'].iloc[idx]) if 'No' in df_rho.columns else idx * 5
                    rho_val = float(df_rho['Betweenness'].iloc[idx])
                    dist_val = float(df_dist['Betweenness'].iloc[idx])

                    # Parse removed nodes if available
                    removed_nodes = []
                    if 'removed_nodes_Betweenness' in df_rho.columns:
                        removed_nodes = fix_list_string(df_rho['removed_nodes_Betweenness'].iloc[idx])

                    results[network_name]['Betweenness'][k] = {
                        'rho': rho_val,
                        'D': dist_val,
                        'removed_nodes': removed_nodes
                    }

    return results


@st.cache_data
def load_roles():
    """
    Get role information for nodes in the network.

    Returns:
        dict: {node_id: role_name}
    """
    data_path = get_data_path()
    csv_path = data_path / "roles" / "Montagna_Roles.csv"

    if not csv_path.exists():
        return {}

    df = pd.read_csv(csv_path)

    roles = {}
    for _, row in df.iterrows():
        try:
            node_id = int(row['Node'].replace('N', ''))
            role = row['Role'] if pd.notna(row['Role']) else "Unknown"
            roles[node_id] = role
        except:
            continue

    return roles


@st.cache_data
def load_all_data():
    """
    Load all data needed for the dashboard.

    Returns:
        dict: Complete data package with networks, arrests, GA results, baselines, roles
    """
    data = {
        'networks': load_networks(),
        'arrests': load_arrests(),
        'ga_results': load_ga_results(),  # For Pareto plot
        'ga_history': load_ga_history_results(),  # For random solution selection
        'baseline_results': load_baseline_results(),
        'roles': load_roles()
    }

    return data


def get_random_solution(data, network_name, strategy, k):
    """
    Get a random solution for the given strategy and k value.
    Uses GA history files for NSGA-II/WS-GA to enable random selection.

    Args:
        data: Loaded data from load_all_data()
        network_name: "Meeting" or "PhoneCalls"
        strategy: "Real-life arrest", "Betweenness", "NSGA-II", or "WS-GA"
        k: Number of nodes to remove (ignored for Real-life arrest)

    Returns:
        tuple: (removed_nodes, rho, D)
    """
    if strategy == "Real-life arrest":
        # Return actual arrested nodes
        arrested_nodes = data['arrests'][network_name]['arrested_nodes']
        # Calculate metrics for arrested nodes
        rho, D = _calculate_metrics_for_nodes(data, network_name, arrested_nodes)
        return (arrested_nodes, rho, D)

    elif strategy == "Betweenness":
        # Get betweenness solution for closest k
        baseline = data['baseline_results'][network_name]['Betweenness']
        available_k = sorted(baseline.keys())

        # Find closest k
        closest_k = min(available_k, key=lambda x: abs(x - k))
        solution = baseline[closest_k]

        return (solution['removed_nodes'], solution['rho'], solution['D'])

    elif strategy in ["NSGA-II", "WS-GA"]:
        # Use GA history for random selection (many solutions per k)
        ga_history = data['ga_history'].get(network_name, {}).get(strategy, {})

        if k in ga_history and ga_history[k]:
            # Random selection from available solutions for this k
            solutions = ga_history[k]
            selected = random.choice(solutions)
            return (selected['solution'], selected['rho'], selected['D'])

        # If exact k not found, find closest
        available_k = sorted(ga_history.keys()) if ga_history else []
        if available_k:
            closest_k = min(available_k, key=lambda x: abs(x - k))
            solutions = ga_history[closest_k]
            selected = random.choice(solutions)
            return (selected['solution'], selected['rho'], selected['D'])

    # Fallback
    return ([], 1.0, 0.0)


def _calculate_metrics_for_nodes(data, network_name, removed_nodes):
    """
    Calculate rho and D for a set of removed nodes.

    Args:
        data: Loaded data
        network_name: Network name
        removed_nodes: List of node IDs to remove

    Returns:
        tuple: (rho, D)
    """
    graph = data['networks'][network_name]['graph'].copy()
    initial_lcc = len(max(nx.connected_components(graph), key=len))

    # Remove nodes
    for node in removed_nodes:
        if node in graph.nodes():
            graph.remove_node(node)

    # Calculate rho (normalized LCC)
    if len(graph.nodes()) > 0:
        remaining_lcc = len(max(nx.connected_components(graph), key=len))
    else:
        remaining_lcc = 0

    rho = remaining_lcc / initial_lcc if initial_lcc > 0 else 0

    # Calculate D (average spatial distance) - simplified, return 0 if not available
    D = 0.0

    return (rho, D)
