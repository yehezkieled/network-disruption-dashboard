"""
Network Disruption Strategy Comparison Dashboard

A Streamlit dashboard for visualizing and comparing different network
disruption strategies on the Montagna criminal network dataset.

This dashboard provides:
1. 3D Pareto Front visualization showing trade-offs between metrics
2. Interactive network graph with removed nodes highlighted
3. Lollipop chart showing role distribution of removed nodes

Author: Research Project
"""

import streamlit as st
import numpy as np

from utils.data_loader import load_all_data, get_random_solution
from utils.pareto_viz import create_3d_pareto
from utils.network_viz import create_network_graph
from utils.lollipop_viz import create_lollipop_chart


def main():
    """Main Streamlit application."""

    # Page configuration
    st.set_page_config(
        page_title="Network Disruption Analysis",
        page_icon="🕸️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Title and description
    st.title("Network Disruption Strategy Comparison")
    st.markdown("""
    **Montagna Criminal Network Analysis**

    This dashboard compares different strategies for disrupting criminal networks:
    - **Real-life arrests**: Actual law enforcement actions
    - **Betweenness targeting**: Algorithm-based on network centrality
    - **NSGA-II**: Multi-objective genetic algorithm (Pareto-optimal)
    - **WS-GA**: Weighted-sum genetic algorithm

    **Metrics:**
    - **ρ (rho)**: Network disruption (normalized LCC) - *lower is better*
    - **D**: Operational cost (spatial distance) - *lower is better*
    """)

    st.markdown("---")

    # Load all data
    with st.spinner("Loading data..."):
        data = load_all_data()

    # Sidebar controls
    st.sidebar.title("Controls")

    # Network selection - Radio buttons
    network_name = st.sidebar.radio(
        "Select Network",
        options=["Meeting", "PhoneCalls"],
        index=0,
        help="Choose which criminal network to analyze"
    )

    # Display network info
    network_info = data['networks'].get(network_name, {})
    if network_info:
        st.sidebar.metric("Network Size", f"{network_info['node_count']} nodes")

    # Get arrested info
    arrest_info = data['arrests'].get(network_name, {})
    k_arrests = arrest_info.get('k_arrests', 0)
    st.sidebar.metric("Real-life Arrests", f"{k_arrests} nodes")

    st.sidebar.markdown("---")

    # Strategy selection - Radio buttons
    strategy = st.sidebar.radio(
        "Strategy",
        options=["Real-life arrest", "Betweenness", "NSGA-II", "WS-GA"],
        index=0,
        help="Select the targeting strategy to visualize"
    )

    # k input (hidden for Real-life arrest)
    if strategy != "Real-life arrest":
        max_k = network_info.get('node_count', 90) - 5  # Leave at least 5 nodes
        k = st.sidebar.number_input(
            "Number of nodes to remove (k)",
            min_value=1,
            max_value=max_k,
            value=min(20, max_k),
            step=1,
            help="Number of nodes to target for removal"
        )
    else:
        k = None  # Will use actual arrested nodes

    # Randomize button for GA strategies
    if strategy in ["NSGA-II", "WS-GA"]:
        if st.sidebar.button("🎲 Randomize Solution"):
            # Clear cache to get new random solution
            st.cache_data.clear()
            st.rerun()
        st.sidebar.caption("Click to see a different solution for the same k")

    st.sidebar.markdown("---")

    # Get solution for selected strategy
    removed_nodes, rho, D = get_random_solution(data, network_name, strategy, k)

    # Display current metrics
    st.sidebar.markdown("**Current Selection:**")
    st.sidebar.info(f"ρ = {rho:.4f}\nD = {D:.4f}\nk = {len(removed_nodes)}")

    # =========================================================================
    # Section 1: 3D Pareto Front Visualization
    # =========================================================================
    st.header("1. 3D Pareto Front: Trade-off Landscape")

    st.markdown("""
    Interactive 3D visualization showing the relationship between:
    - **x-axis**: ρ (network disruption) - lower is better
    - **y-axis**: k (nodes removed)
    - **z-axis**: D (spatial distance) - lower is better

    **Colors:**
    - 🔵 **Blue**: NSGA-II (Multi-objective GA)
    - 🔴 **Red**: WS-GA (Weighted-sum GA)
    - ⚫ **Gray**: Betweenness (Centrality-based)
    """)

    # Create 3D Pareto plot
    fig_3d = create_3d_pareto(data, network_name)
    st.plotly_chart(fig_3d, use_container_width=True)

    st.markdown("---")

    # =========================================================================
    # Section 2: Network Visualization
    # =========================================================================
    st.header("2. Network Disruption Visualization")

    st.markdown(f"""
    Network visualization showing **{strategy}** strategy with **k={len(removed_nodes)}** nodes removed.
    - 🔴 **Red nodes**: Targeted/removed individuals
    - 🔵 **Blue nodes**: Remaining network members
    - Hover over nodes to see ID and role information
    """)

    # Create network graph
    network_fig = create_network_graph(data, network_name, removed_nodes, strategy)
    st.plotly_chart(network_fig, use_container_width=True)

    st.markdown("---")

    # =========================================================================
    # Section 3: Lollipop Chart (Role Distribution)
    # =========================================================================
    st.header("3. Role Distribution of Removed Nodes")

    st.markdown("""
    Distribution of roles among the targeted individuals.
    """)

    # Create lollipop chart
    lollipop_fig = create_lollipop_chart(data, removed_nodes, network_name)
    st.plotly_chart(lollipop_fig, use_container_width=True)

    # Footer
    st.markdown("---")
    st.markdown("""
    **About This Dashboard:**
    - Data source: Montagna criminal network dataset
    - Visualizations: Plotly (interactive)
    - Framework: Streamlit
    """)


if __name__ == "__main__":
    main()
