import matplotlib.pyplot as plt
from sklearn.manifold import TSNE
import plotly.graph_objects as go

class VectorSpaceVisualizer:
    def __init__(self):
        self.reducer = TSNE(n_components=2, random_state=42)
    
    def plot_planet_clusters(self, vectors, labels):
        """Visualiza clusters de exoplanetas en espacio reducido"""
        # Reducción dimensional para visualización
        reduced_vectors = self.reducer.fit_transform(vectors)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=reduced_vectors[:, 0],
            y=reduced_vectors[:, 1],
            mode='markers',
            marker=dict(size=8, color=labels),
            text=labels
        ))
        fig.update_layout(title="Mapa de Clusters de Exoplanetas")
        return fig