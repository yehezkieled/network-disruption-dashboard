"""
Network visualization utilities using Plotly.

Creates interactive network graphs showing removed nodes highlighted in red.
"""

import networkx as nx
import plotly.graph_objects as go
import streamlit as st


@st.cache_data
def compute_layout(_graph, network_name, layout_type='spring', seed=42):
    """
    Compute node positions for network visualization.

    Args:
        _graph: NetworkX graph (using underscore prefix for Streamlit cache compatibility)
        network_name: "Meeting" or "PhoneCalls" (used for cache key differentiation)
        layout_type: 'spring' or 'kamada_kawai'
        seed: Random seed for reproducible layouts

    Returns:
        dict: {node_id: (x, y)}
    """
    if layout_type == 'kamada_kawai':
        try:
            pos = nx.kamada_kawai_layout(_graph)
        except:
            pos = nx.spring_layout(_graph, seed=seed)
    else:
        pos = nx.spring_layout(_graph, seed=seed, k=0.8, iterations=100)

    return pos


def create_network_graph(data, network_name, removed_nodes, strategy):
    """
    Create interactive network graph with removed nodes highlighted.

    Args:
        data: Loaded data from load_all_data()
        network_name: "Meeting" or "PhoneCalls"
        removed_nodes: List of node IDs to highlight as removed
        strategy: Strategy name for the title

    Returns:
        plotly.graph_objects.Figure
    """
    graph = data['networks'][network_name]['graph']
    roles = data['roles']

    # Compute layout (cached for performance, network_name differentiates cache entries)
    pos = compute_layout(graph, network_name, layout_type='spring')

    removed_set = set(removed_nodes)

    # Create edge traces
    edge_x = []
    edge_y = []

    for edge in graph.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=0.5, color='#888'),
        hoverinfo='none',
        mode='lines',
        opacity=0.4
    )

    # Create node traces (separate for removed and remaining)
    node_x_removed = []
    node_y_removed = []
    node_text_removed = []
    node_ids_removed = []

    node_x_remaining = []
    node_y_remaining = []
    node_text_remaining = []

    for node in graph.nodes():
        x, y = pos[node]
        role = roles.get(node, "Unknown")
        hover_text = f"Node: {node}<br>Role: {role}"

        if node in removed_set:
            node_x_removed.append(x)
            node_y_removed.append(y)
            node_text_removed.append(hover_text)
            node_ids_removed.append(node)
        else:
            node_x_remaining.append(x)
            node_y_remaining.append(y)
            node_text_remaining.append(hover_text)

    # Remaining nodes trace (light blue)
    node_trace_remaining = go.Scatter(
        x=node_x_remaining,
        y=node_y_remaining,
        mode='markers',
        hoverinfo='text',
        text=node_text_remaining,
        marker=dict(
            size=8,
            color='lightblue',
            line=dict(width=1, color='#4a90d9')
        ),
        name='Remaining Nodes'
    )

    # Removed nodes trace (red)
    node_trace_removed = go.Scatter(
        x=node_x_removed,
        y=node_y_removed,
        mode='markers',
        hoverinfo='text',
        text=node_text_removed,
        marker=dict(
            size=12,
            color='#ff4444',
            line=dict(width=2, color='#cc0000')
        ),
        name='Removed Nodes'
    )

    # Create figure
    k = len(removed_nodes)
    title = f"{strategy} on {network_name} Network (k={k})"

    fig = go.Figure(
        data=[edge_trace, node_trace_remaining, node_trace_removed],
        layout=go.Layout(
            title=dict(
                text=title,
                x=0.5,
                xanchor='center'
            ),
            showlegend=True,
            hovermode='closest',
            margin=dict(b=20, l=5, r=5, t=40),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor='white',
            height=600,
            legend=dict(
                x=0.01,
                y=0.99,
                xanchor='left',
                yanchor='top',
                bgcolor='rgba(255,255,255,0.8)'
            )
        )
    )

    return fig


def create_compact_network(data, network_name, removed_nodes, strategy):
    """
    Create a more compact network visualization suitable for side-by-side display.

    Args:
        data: Loaded data from load_all_data()
        network_name: "Meeting" or "PhoneCalls"
        removed_nodes: List of node IDs to highlight as removed
        strategy: Strategy name for the title

    Returns:
        plotly.graph_objects.Figure
    """
    graph = data['networks'][network_name]['graph']
    roles = data['roles']

    pos = compute_layout(graph, network_name, layout_type='spring')
    removed_set = set(removed_nodes)

    # Create edge traces
    edge_x = []
    edge_y = []

    for edge in graph.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=0.3, color='#aaa'),
        hoverinfo='none',
        mode='lines',
        opacity=0.3
    )

    # Single node trace with colors
    node_x = []
    node_y = []
    node_colors = []
    node_sizes = []
    node_text = []

    for node in graph.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)

        role = roles.get(node, "Unknown")
        node_text.append(f"Node: {node}<br>Role: {role}")

        if node in removed_set:
            node_colors.append('#ff4444')
            node_sizes.append(10)
        else:
            node_colors.append('#cccccc')
            node_sizes.append(6)

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode='markers',
        hoverinfo='text',
        text=node_text,
        marker=dict(
            size=node_sizes,
            color=node_colors,
            line=dict(width=0.5, color='#666')
        ),
        showlegend=False
    )

    k = len(removed_nodes)
    fig = go.Figure(
        data=[edge_trace, node_trace],
        layout=go.Layout(
            title=dict(
                text=f"{strategy} (k={k})",
                x=0.5,
                xanchor='center',
                font=dict(size=12)
            ),
            showlegend=False,
            hovermode='closest',
            margin=dict(b=10, l=5, r=5, t=30),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor='white',
            height=350
        )
    )

    return fig
