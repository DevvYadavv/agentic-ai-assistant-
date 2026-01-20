import streamlit as st
import plotly.graph_objects as go
from typing import List, Dict

class FlowVisualizer:
    """n8n-style flow visualization"""
    
    @staticmethod
    def create_flow_diagram(flow_steps: List[Dict]):
        """Create an interactive flow diagram"""
        
        if not flow_steps:
            return None
        
        # Prepare data
        x_positions = []
        y_positions = []
        node_colors = []
        node_texts = []
        hover_texts = []
        
        # Color mapping
        color_map = {
            "active": "#FFA500",  # Orange
            "completed": "#28a745",  # Green
            "error": "#dc3545",  # Red
            "pending": "#6c757d"  # Gray
        }
        
        for i, step in enumerate(flow_steps):
            x_positions.append(i)
            y_positions.append(0)
            
            status = step.get("status", "pending")
            node_colors.append(color_map.get(status, "#6c757d"))
            
            agent_name = step.get("agent", "Unknown")
            node_texts.append(agent_name)
            
            # Hover text
            hover_text = f"<b>{agent_name}</b><br>"
            hover_text += f"Action: {step.get('action', 'N/A')}<br>"
            hover_text += f"Status: {status}<br>"
            
            if "result" in step:
                hover_text += f"Result: {step['result']}<br>"
            if "decision" in step:
                hover_text += f"Decision: {step['decision']}<br>"
            if "error" in step:
                hover_text += f"Error: {step['error']}<br>"
            
            hover_texts.append(hover_text)
        
        # Create figure
        fig = go.Figure()
        
        # Add edges (connections)
        for i in range(len(flow_steps) - 1):
            fig.add_trace(go.Scatter(
                x=[x_positions[i], x_positions[i+1]],
                y=[y_positions[i], y_positions[i+1]],
                mode='lines',
                line=dict(color='#adb5bd', width=2),
                hoverinfo='skip',
                showlegend=False
            ))
        
        # Add nodes
        fig.add_trace(go.Scatter(
            x=x_positions,
            y=y_positions,
            mode='markers+text',
            marker=dict(
                size=60,
                color=node_colors,
                line=dict(color='white', width=2)
            ),
            text=node_texts,
            textposition="bottom center",
            textfont=dict(size=10, color='white'),
            hovertext=hover_texts,
            hoverinfo='text',
            showlegend=False
        ))
        
        # Update layout
        fig.update_layout(
            title="Agent Workflow Execution",
            showlegend=False,
            height=250,
            margin=dict(l=20, r=20, t=40, b=20),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
            yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
            hovermode='closest'
        )
        
        return fig
    
    @staticmethod
    def render_flow(flow_steps: List[Dict]):
        """Render the flow visualization"""
        
        if not flow_steps:
            st.info("No workflow steps to display yet")
            return
        
        fig = FlowVisualizer.create_flow_diagram(flow_steps)
        
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        
        # Show detailed steps in expander
        with st.expander("📋 Detailed Workflow Steps", expanded=False):
            for i, step in enumerate(flow_steps, 1):
                status_emoji = {
                    "active": "🔄",
                    "completed": "✅",
                    "error": "❌",
                    "pending": "⏳"
                }.get(step.get("status", "pending"), "⏳")
                
                st.markdown(f"**{i}. {status_emoji} {step.get('agent', 'Unknown')}**")
                st.markdown(f"   - Action: {step.get('action', 'N/A')}")
                
                if "decision" in step:
                    st.markdown(f"   - Decision: {step['decision']}")
                if "result" in step:
                    st.markdown(f"   - Result: {step['result']}")
                if "error" in step:
                    st.markdown(f"   - ❌ Error: {step['error']}")
                
                st.markdown("---")

flow_visualizer = FlowVisualizer()