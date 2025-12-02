"""
Lollipop chart visualization for role distribution.

Shows the distribution of roles among removed nodes with animated growing bars.
"""

import plotly.graph_objects as go
from collections import Counter


def create_lollipop_chart(data, removed_nodes, network_name):
    """
    Create lollipop chart showing role distribution of removed nodes.
    Shows final state directly without requiring animation click.

    Args:
        data: Loaded data from load_all_data()
        removed_nodes: List of removed node IDs
        network_name: Name of the network (for title)

    Returns:
        plotly.graph_objects.Figure
    """
    roles = data['roles']

    # Count roles of removed nodes
    role_counts = Counter()
    for node in removed_nodes:
        node_role = roles.get(node, "Unknown")
        role_counts[node_role] += 1

    # Sort by count (descending)
    sorted_roles = sorted(role_counts.items(), key=lambda x: x[1], reverse=True)

    if not sorted_roles:
        # Empty chart if no removed nodes
        fig = go.Figure()
        fig.update_layout(
            title="No nodes removed",
            height=400
        )
        return fig

    role_names = [r[0] for r in sorted_roles]
    counts = [r[1] for r in sorted_roles]
    max_count = max(counts)

    # Create color gradient based on count
    colors = [f'rgba(70, 130, 180, {0.5 + 0.5 * c / max_count})' for c in counts]

    fig = go.Figure()

    # Add stem lines (from 0 to count for each role)
    for i, (role, count) in enumerate(sorted_roles):
        fig.add_trace(go.Scatter(
            x=[0, count],
            y=[role, role],
            mode='lines',
            line=dict(color='steelblue', width=3),
            showlegend=False,
            hoverinfo='skip'
        ))

    # Add lollipop heads (markers at the end)
    fig.add_trace(go.Scatter(
        x=counts,
        y=role_names,
        mode='markers+text',
        marker=dict(
            size=25,
            color=colors,
            line=dict(width=2, color='darkblue')
        ),
        text=counts,
        textposition='middle right',
        textfont=dict(size=14, color='black'),
        hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>',
        showlegend=False
    ))

    # Layout - no animation buttons, shows final state directly
    fig.update_layout(
        title=dict(
            text=f"Role Distribution of {len(removed_nodes)} Removed Nodes",
            x=0.5,
            xanchor='center'
        ),
        xaxis=dict(
            title='Number of Individuals',
            range=[0, max_count * 1.3],
            showgrid=True,
            gridcolor='lightgray'
        ),
        yaxis=dict(
            title='',
            autorange='reversed',  # Keep original order (highest count at top)
            categoryorder='array',
            categoryarray=role_names
        ),
        plot_bgcolor='white',
        height=max(300, len(sorted_roles) * 60 + 100),
        margin=dict(l=150, r=80, t=60, b=40)
    )

    return fig


def create_static_lollipop(data, removed_nodes, network_name):
    """
    Create static lollipop chart (no animation) for faster rendering.

    Args:
        data: Loaded data from load_all_data()
        removed_nodes: List of removed node IDs
        network_name: Name of the network

    Returns:
        plotly.graph_objects.Figure
    """
    roles = data['roles']

    # Count roles of removed nodes
    role_counts = Counter()
    for node in removed_nodes:
        node_role = roles.get(node, "Unknown")
        role_counts[node_role] += 1

    sorted_roles = sorted(role_counts.items(), key=lambda x: x[1], reverse=True)

    if not sorted_roles:
        fig = go.Figure()
        fig.update_layout(
            title="No nodes removed",
            height=300
        )
        return fig

    role_names = [r[0] for r in sorted_roles]
    counts = [r[1] for r in sorted_roles]
    max_count = max(counts)

    colors = [f'rgba(70, 130, 180, {0.5 + 0.5 * c / max_count})' for c in counts]

    fig = go.Figure()

    # Add horizontal bar lines
    for role, count in sorted_roles:
        fig.add_trace(go.Scatter(
            x=[0, count],
            y=[role, role],
            mode='lines',
            line=dict(color='steelblue', width=3),
            showlegend=False,
            hoverinfo='skip'
        ))

    # Add markers at the end of bars
    fig.add_trace(go.Scatter(
        x=counts,
        y=role_names,
        mode='markers+text',
        marker=dict(
            size=25,
            color=colors,
            line=dict(width=2, color='darkblue')
        ),
        text=counts,
        textposition='middle right',
        textfont=dict(size=14, color='black'),
        hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>',
        showlegend=False
    ))

    fig.update_layout(
        title=dict(
            text=f"Role Distribution of {len(removed_nodes)} Removed Nodes",
            x=0.5,
            xanchor='center'
        ),
        xaxis=dict(
            title='Number of Individuals',
            range=[0, max_count * 1.3],
            showgrid=True,
            gridcolor='lightgray'
        ),
        yaxis=dict(
            title='',
            categoryorder='array',
            categoryarray=role_names[::-1]  # Reverse for top-to-bottom
        ),
        plot_bgcolor='white',
        height=max(300, len(sorted_roles) * 60 + 100),
        margin=dict(l=180, r=80, t=60, b=40)
    )

    return fig


def create_role_comparison(data, solutions_dict, network_name):
    """
    Create grouped bar chart comparing role distributions across strategies.

    Args:
        data: Loaded data from load_all_data()
        solutions_dict: Dict {strategy_name: removed_nodes_list}
        network_name: Name of the network

    Returns:
        plotly.graph_objects.Figure
    """
    roles = data['roles']

    # Get role counts for each strategy
    all_roles = set()
    strategy_counts = {}

    for strategy_name, removed_nodes in solutions_dict.items():
        counts = Counter()
        for node in removed_nodes:
            role = roles.get(node, "Unknown")
            counts[role] += 1
            all_roles.add(role)
        strategy_counts[strategy_name] = counts

    # Sort roles alphabetically
    sorted_roles = sorted(all_roles)

    fig = go.Figure()

    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

    for i, (strategy_name, counts) in enumerate(strategy_counts.items()):
        role_values = [counts.get(role, 0) for role in sorted_roles]

        fig.add_trace(go.Bar(
            name=strategy_name,
            x=sorted_roles,
            y=role_values,
            marker_color=colors[i % len(colors)]
        ))

    fig.update_layout(
        title=dict(
            text=f"Role Distribution Comparison: {network_name}",
            x=0.5,
            xanchor='center'
        ),
        xaxis=dict(title='Role'),
        yaxis=dict(title='Count'),
        barmode='group',
        height=400,
        plot_bgcolor='white'
    )

    return fig
