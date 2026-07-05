"""
3D VISUALIZATION SYSTEM - Interactive 3D graphs and network maps
Create blueprints, network topology, mathematical visualizations
"""
import time
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import numpy as np
from typing import List, Dict, Tuple
import logging
from pathlib import Path
from config import Config

logger = logging.getLogger(__name__)

class Visualization3D:
    def __init__(self):
        self.output_dir = Config.DATA_DIR / "visualizations"
        self.output_dir.mkdir(exist_ok=True)
    
    def create_network_map_3d(
        self,
        nodes: List[Dict],
        edges: List[Dict],
        title: str = "Network Topology"
    ) -> str:
        """
        Create 3D network topology visualization
        nodes: [{'id', 'label', 'type', 'x', 'y', 'z'}]
        edges: [{'source', 'target'}]
        """
        logger.info("Creating 3D network map")
        
        # Extract node positions
        node_x = [node['x'] for node in nodes]
        node_y = [node['y'] for node in nodes]
        node_z = [node['z'] for node in nodes]
        node_text = [node['label'] for node in nodes]
        node_types = [node.get('type', 'device') for node in nodes]
        
        # Create node ID to index mapping
        node_map = {node['id']: i for i, node in enumerate(nodes)}
        
        # Prepare edge traces
        edge_traces = []
        
        for edge in edges:
            src_idx = node_map.get(edge['source'])
            dst_idx = node_map.get(edge['target'])
            
            if src_idx is not None and dst_idx is not None:
                edge_trace = go.Scatter3d(
                    x=[node_x[src_idx], node_x[dst_idx], None],
                    y=[node_y[src_idx], node_y[dst_idx], None],
                    z=[node_z[src_idx], node_z[dst_idx], None],
                    mode='lines',
                    line=dict(color='rgba(125, 125, 125, 0.5)', width=2),
                    hoverinfo='none',
                    showlegend=False
                )
                edge_traces.append(edge_trace)
        
        # Color map for node types
        color_map = {
            'gateway': 'red',
            'device': 'blue',
            'server': 'green',
            'unknown': 'gray'
        }
        
        node_colors = [color_map.get(t, 'blue') for t in node_types]
        
        # Create node trace
        node_trace = go.Scatter3d(
            x=node_x,
            y=node_y,
            z=node_z,
            mode='markers+text',
            marker=dict(
                size=12,
                color=node_colors,
                line=dict(color='white', width=2),
                symbol='circle'
            ),
            text=node_text,
            textposition='top center',
            textfont=dict(size=10),
            hovertext=node_text,
            hoverinfo='text',
            name='Devices'
        )
        
        # Create figure
        fig = go.Figure(data=edge_traces + [node_trace])
        
        fig.update_layout(
            title=title,
            scene=dict(
                xaxis=dict(showgrid=True, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=True, zeroline=False, showticklabels=False),
                zaxis=dict(showgrid=True, zeroline=False, showticklabels=False),
                bgcolor='rgba(240, 240, 240, 0.9)'
            ),
            showlegend=True,
            hovermode='closest',
            margin=dict(l=0, r=0, b=0, t=40)
        )
        
        # Save to file
        output_path = self.output_dir / f"network_map_{int(time.time())}.html"
        fig.write_html(str(output_path))
        
        logger.info(f"Network map saved to {output_path}")
        return str(output_path)
    
    def create_mathematical_surface(
        self,
        x_data: List,
        y_data: List,
        z_data: List,
        title: str = "Mathematical Surface"
    ) -> str:
        """Create 3D mathematical surface plot"""
        
        fig = go.Figure(data=[go.Surface(
            x=x_data,
            y=y_data,
            z=z_data,
            colorscale='Viridis'
        )])
        
        fig.update_layout(
            title=title,
            scene=dict(
                xaxis_title='X',
                yaxis_title='Y',
                zaxis_title='Z'
            ),
            autosize=True,
            margin=dict(l=65, r=50, b=65, t=90)
        )
        
        output_path = self.output_dir / f"surface_{int(time.time())}.html"
        fig.write_html(str(output_path))
        
        return str(output_path)
    
    def create_scatter_3d(
        self,
        data_points: List[Tuple[float, float, float]],
        labels: List[str] = None,
        title: str = "3D Scatter Plot"
    ) -> str:
        """Create 3D scatter plot"""
        
        x = [p[0] for p in data_points]
        y = [p[1] for p in data_points]
        z = [p[2] for p in data_points]
        
        fig = go.Figure(data=[go.Scatter3d(
            x=x, y=y, z=z,
            mode='markers',
            marker=dict(
                size=8,
                color=z,
                colorscale='Plasma',
                showscale=True
            ),
            text=labels,
            hoverinfo='text'
        )])
        
        fig.update_layout(
            title=title,
            scene=dict(
                xaxis_title='X',
                yaxis_title='Y',
                zaxis_title='Z'
            )
        )
        
        output_path = self.output_dir / f"scatter3d_{int(time.time())}.html"
        fig.write_html(str(output_path))
        
        return str(output_path)
    
    def create_vector_field_3d(
        self,
        x: np.ndarray,
        y: np.ndarray,
        z: np.ndarray,
        u: np.ndarray,
        v: np.ndarray,
        w: np.ndarray,
        title: str = "3D Vector Field"
    ) -> str:
        """Create 3D vector field visualization"""
        
        fig = go.Figure(data=go.Cone(
            x=x.flatten(),
            y=y.flatten(),
            z=z.flatten(),
            u=u.flatten(),
            v=v.flatten(),
            w=w.flatten(),
            colorscale='Viridis',
            sizemode="absolute",
            sizeref=0.5
        ))
        
        fig.update_layout(
            title=title,
            scene=dict(
                aspectmode='data',
                camera_eye=dict(x=1.5, y=1.5, z=1.5)
            )
        )
        
        output_path = self.output_dir / f"vectorfield_{int(time.time())}.html"
        fig.write_html(str(output_path))
        
        return str(output_path)
    
    def create_blueprint(
        self,
        components: List[Dict],
        connections: List[Dict],
        blueprint_type: str = "system"
    ) -> str:
        """
        Create technical blueprint visualization
        components: [{'id', 'name', 'type', 'position': (x, y, z), 'properties'}]
        connections: [{'from', 'to', 'type'}]
        """
        
        # Extract positions
        x = [c['position'][0] for c in components]
        y = [c['position'][1] for c in components]
        z = [c['position'][2] for c in components]
        labels = [c['name'] for c in components]
        
        # Create component trace
        component_trace = go.Scatter3d(
            x=x, y=y, z=z,
            mode='markers+text',
            marker=dict(
                size=15,
                color='lightblue',
                line=dict(color='darkblue', width=2)
            ),
            text=labels,
            textposition='top center'
        )
        
        # Create connection traces
        connection_traces = []
        comp_map = {c['id']: i for i, c in enumerate(components)}
        
        for conn in connections:
            from_idx = comp_map.get(conn['from'])
            to_idx = comp_map.get(conn['to'])
            
            if from_idx is not None and to_idx is not None:
                conn_trace = go.Scatter3d(
                    x=[x[from_idx], x[to_idx], None],
                    y=[y[from_idx], y[to_idx], None],
                    z=[z[from_idx], z[to_idx], None],
                    mode='lines',
                    line=dict(color='gray', width=3),
                    showlegend=False
                )
                connection_traces.append(conn_trace)
        
        fig = go.Figure(data=connection_traces + [component_trace])
        
        fig.update_layout(
            title=f"{blueprint_type.title()} Blueprint",
            scene=dict(
                xaxis=dict(showgrid=True, gridcolor='lightgray'),
                yaxis=dict(showgrid=True, gridcolor='lightgray'),
                zaxis=dict(showgrid=True, gridcolor='lightgray'),
                bgcolor='white'
            ),
            paper_bgcolor='white',
            plot_bgcolor='white'
        )
        
        output_path = self.output_dir / f"blueprint_{blueprint_type}_{int(time.time())}.html"
        fig.write_html(str(output_path))
        
        return str(output_path)
