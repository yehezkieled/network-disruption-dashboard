"""
Pareto front visualization utilities.

Creates 3D scatter plots showing trade-offs between ρ, k, and D for all methods.
"""

import plotly.graph_objects as go


def create_3d_pareto(data, network_name):
    """
    Create interactive 3D Pareto plot using Plotly.

    Args:
        data: Loaded data from load_all_data()
        network_name: Name of the network ("Meeting" or "PhoneCalls")

    Returns:
        plotly.graph_objects.Figure
    """
    fig = go.Figure()

    ga_results = data['ga_results']
    baseline_results = data['baseline_results']

    # Color scheme matching the thesis
    colors = {
        'NSGA-II': '#1f77b4',   # Blue
        'WS-GA': '#ff4444',     # Red
        'Betweenness': '#888888'  # Gray
    }

    # Add NSGA-II data
    if network_name in ga_results and 'NSGA-II' in ga_results[network_name]:
        nsga_data = ga_results[network_name]['NSGA-II']

        nsga_rho = []
        nsga_k = []
        nsga_D = []

        for k, solutions in nsga_data.items():
            for sol in solutions:
                nsga_rho.append(sol['rho'])
                nsga_k.append(k)
                nsga_D.append(sol['D'])

        fig.add_trace(go.Scatter3d(
            x=nsga_rho,
            y=nsga_k,
            z=nsga_D,
            mode='markers',
            name='NSGA-II',
            marker=dict(
                size=3,
                color=colors['NSGA-II'],
                opacity=0.7
            ),
            hovertemplate='<b>NSGA-II</b><br>ρ=%{x:.3f}<br>k=%{y}<br>D=%{z:.3f}<extra></extra>'
        ))

    # Add WS-GA data
    if network_name in ga_results and 'WS-GA' in ga_results[network_name]:
        wsga_data = ga_results[network_name]['WS-GA']

        wsga_rho = []
        wsga_k = []
        wsga_D = []

        for k, solutions in wsga_data.items():
            for sol in solutions:
                wsga_rho.append(sol['rho'])
                wsga_k.append(k)
                wsga_D.append(sol['D'])

        fig.add_trace(go.Scatter3d(
            x=wsga_rho,
            y=wsga_k,
            z=wsga_D,
            mode='markers',
            name='WS-GA',
            marker=dict(
                size=3,
                color=colors['WS-GA'],
                opacity=0.7
            ),
            hovertemplate='<b>WS-GA</b><br>ρ=%{x:.3f}<br>k=%{y}<br>D=%{z:.3f}<extra></extra>'
        ))

    # Add Betweenness data
    if network_name in baseline_results and 'Betweenness' in baseline_results[network_name]:
        betweenness_data = baseline_results[network_name]['Betweenness']

        bet_rho = []
        bet_k = []
        bet_D = []

        for k, solution in betweenness_data.items():
            if k > 0:  # Skip k=0
                bet_rho.append(solution['rho'])
                bet_k.append(k)
                bet_D.append(solution['D'])

        fig.add_trace(go.Scatter3d(
            x=bet_rho,
            y=bet_k,
            z=bet_D,
            mode='markers',
            name='Betweenness',
            marker=dict(
                size=3,
                color=colors['Betweenness'],
                opacity=0.7
            ),
            hovertemplate='<b>Betweenness</b><br>ρ=%{x:.3f}<br>k=%{y}<br>D=%{z:.3f}<extra></extra>'
        ))

    # Update layout
    fig.update_layout(
        title=dict(
            text=f"3D Pareto Front: {network_name} Network",
            x=0.5,
            xanchor='center'
        ),
        scene=dict(
            xaxis=dict(title='ρ (Network Disruption)', range=[0, 1]),
            yaxis=dict(title='k (Nodes Removed)'),
            zaxis=dict(title='D (Spatial Distance)', range=[0, 1]),
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.3)
            ),
            dragmode='turntable'
        ),
        height=500,
        showlegend=True,
        legend=dict(
            x=0.7,
            y=0.95,
            xanchor='left',
            yanchor='top'
        ),
        margin=dict(l=0, r=0, t=40, b=0)
    )

    return fig


def create_2d_pareto(data, network_name, highlight_solution=None):
    """
    Create 2D Pareto plot (ρ vs D) for a specific network.

    Args:
        data: Loaded data from load_all_data()
        network_name: Name of the network
        highlight_solution: Optional tuple (rho, D, strategy) to highlight

    Returns:
        plotly.graph_objects.Figure
    """
    fig = go.Figure()

    ga_results = data['ga_results']
    baseline_results = data['baseline_results']

    colors = {
        'NSGA-II': '#1f77b4',
        'WS-GA': '#ff7f0e',
        'Betweenness': '#2ca02c'
    }

    # Add NSGA-II data
    if network_name in ga_results and 'NSGA-II' in ga_results[network_name]:
        nsga_data = ga_results[network_name]['NSGA-II']

        nsga_rho = []
        nsga_D = []
        nsga_k = []

        for k, solutions in nsga_data.items():
            for sol in solutions:
                nsga_rho.append(sol['rho'])
                nsga_D.append(sol['D'])
                nsga_k.append(k)

        fig.add_trace(go.Scatter(
            x=nsga_D,
            y=nsga_rho,
            mode='markers',
            name='NSGA-II',
            marker=dict(size=4, color=colors['NSGA-II'], opacity=0.6),
            text=nsga_k,
            hovertemplate='<b>NSGA-II</b><br>k=%{text}<br>D=%{x:.3f}<br>ρ=%{y:.3f}<extra></extra>'
        ))

    # Add WS-GA data
    if network_name in ga_results and 'WS-GA' in ga_results[network_name]:
        wsga_data = ga_results[network_name]['WS-GA']

        wsga_rho = []
        wsga_D = []
        wsga_k = []

        for k, solutions in wsga_data.items():
            for sol in solutions:
                wsga_rho.append(sol['rho'])
                wsga_D.append(sol['D'])
                wsga_k.append(k)

        fig.add_trace(go.Scatter(
            x=wsga_D,
            y=wsga_rho,
            mode='markers',
            name='WS-GA',
            marker=dict(size=4, color=colors['WS-GA'], opacity=0.6),
            text=wsga_k,
            hovertemplate='<b>WS-GA</b><br>k=%{text}<br>D=%{x:.3f}<br>ρ=%{y:.3f}<extra></extra>'
        ))

    # Add Betweenness trajectory
    if network_name in baseline_results and 'Betweenness' in baseline_results[network_name]:
        betweenness_data = baseline_results[network_name]['Betweenness']

        bet_rho = []
        bet_D = []
        bet_k = []

        for k, solution in sorted(betweenness_data.items()):
            bet_rho.append(solution['rho'])
            bet_D.append(solution['D'])
            bet_k.append(k)

        fig.add_trace(go.Scatter(
            x=bet_D,
            y=bet_rho,
            mode='lines+markers',
            name='Betweenness',
            line=dict(color=colors['Betweenness'], width=2),
            marker=dict(size=3),
            text=bet_k,
            hovertemplate='<b>Betweenness</b><br>k=%{text}<br>D=%{x:.3f}<br>ρ=%{y:.3f}<extra></extra>'
        ))

    # Highlight selected solution if provided
    if highlight_solution:
        rho, D, strategy = highlight_solution
        fig.add_trace(go.Scatter(
            x=[D],
            y=[rho],
            mode='markers',
            name=f'Selected ({strategy})',
            marker=dict(
                size=15,
                color='red',
                symbol='star',
                line=dict(width=2, color='black')
            ),
            hovertemplate=f'<b>{strategy}</b><br>D={D:.3f}<br>ρ={rho:.3f}<extra></extra>'
        ))

    fig.update_layout(
        title=dict(
            text=f"Trade-off Landscape: {network_name}",
            x=0.5,
            xanchor='center'
        ),
        xaxis=dict(
            title='Operational Cost (D)',
            showgrid=True,
            gridcolor='lightgray'
        ),
        yaxis=dict(
            title='Network Disruption (ρ)',
            showgrid=True,
            gridcolor='lightgray'
        ),
        hovermode='closest',
        plot_bgcolor='white',
        height=500,
        showlegend=True
    )

    return fig
