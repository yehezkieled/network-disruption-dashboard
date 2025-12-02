# Network Disruption Strategy Comparison Dashboard

An interactive Streamlit dashboard for visualizing and comparing different network disruption strategies on the Montagna criminal network dataset.

## Overview

This dashboard provides three main visualizations:

1. **3D Pareto Front**: Interactive 3D scatter plot showing the trade-off landscape between network disruption (ρ), number of nodes removed (k), and spatial distance (D).

2. **Network Visualization**: Interactive network graph showing the full network with removed/targeted nodes highlighted in red.

3. **Role Distribution (Lollipop Chart)**: Animated chart showing the distribution of roles among the targeted individuals.

## Features

- **Network Selection**: Switch between Meeting and PhoneCalls networks
- **Strategy Comparison**: Compare four targeting strategies:
  - Real-life arrest (actual law enforcement actions)
  - Betweenness (centrality-based targeting)
  - NSGA-II (multi-objective genetic algorithm)
  - WS-GA (weighted-sum genetic algorithm)
- **Adjustable Parameters**: Select the number of nodes to remove (k)
- **Random Solution Sampling**: Get different Pareto-optimal solutions for GA strategies

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/network-disruption-demo.git
cd network-disruption-demo
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the dashboard:
```bash
streamlit run app.py
```

## Project Structure

```
streamlit-demo/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── data/
│   ├── graphs/                 # Network GraphML files
│   │   ├── Meeting.graphml
│   │   ├── PhoneCalls.graphml
│   │   └── min_max_distance.csv
│   ├── ga_results/             # Genetic algorithm results
│   │   ├── GA_removal_Meeting_nsga_3_Meeting.csv
│   │   ├── GA_removal_Meeting_basic_multiga_3_Meeting.csv
│   │   ├── GA_removal_PhoneCalls_nsga_3_PhoneCalls.csv
│   │   └── GA_removal_PhoneCalls_basic_multiga_3_PhoneCalls.csv
│   ├── baseline_results/       # Betweenness baseline results
│   │   ├── rho/
│   │   └── spatial_distance/
│   └── roles/
│       └── Montagna_Roles.csv  # Node role information
└── utils/
    ├── __init__.py
    ├── data_loader.py          # Data loading utilities
    ├── pareto_viz.py           # 3D Pareto visualization
    ├── network_viz.py          # Network graph visualization
    └── lollipop_viz.py         # Lollipop chart with animation
```

## Metrics

- **ρ (rho)**: Network disruption metric - normalized largest connected component. Lower values indicate more effective disruption.
- **D**: Operational cost - spatial distance. Lower values indicate lower operational cost.
- **k**: Number of nodes removed from the network.

## Data Source

This dashboard uses the Montagna criminal network dataset, which represents connections between individuals in a criminal organization based on:
- **Meeting network**: Co-attendance at meetings
- **PhoneCalls network**: Phone call communications

## License

This project is for research and educational purposes.

## Acknowledgments

- Network data: Montagna criminal network dataset
- Visualization: Plotly
- Framework: Streamlit
