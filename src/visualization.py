"""
Módulo de visualização para gerar gráficos e diagramas do grafo e rotas.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from typing import List, Optional
from src.graph import Graph, Node
from src.search_algorithms import SearchResult
from src.clustering import KMeansClustering


def plot_graph(graph: Graph, title: str = "Grafo da Cidade", 
               save_path: Optional[str] = None, show: bool = True):
    """
    Visualiza o grafo com todos os nós e arestas.
    """
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Plota arestas
    for node_id, edges in graph.edges.items():
        node = graph.get_node(node_id)
        for edge in edges:
            ax.plot([node.x, edge.to_node.x], [node.y, edge.to_node.y], 
                   'gray', alpha=0.3, linewidth=0.5)
    
    # Plota nós
    for node in graph.get_all_nodes():
        ax.plot(node.x, node.y, 'o', markersize=8, color='blue')
        ax.text(node.x + 0.1, node.y + 0.1, node.name, fontsize=8)
    
    ax.set_xlabel('Coordenada X')
    ax.set_ylabel('Coordenada Y')
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    if show:
        plt.show()
    else:
        plt.close()


def plot_route(graph: Graph, result: SearchResult, 
              title: str = "Rota Otimizada",
              save_path: Optional[str] = None, show: bool = True):
    """
    Visualiza uma rota específica no grafo.
    """
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Plota todas as arestas do grafo (background)
    for node_id, edges in graph.edges.items():
        node = graph.get_node(node_id)
        for edge in edges:
            ax.plot([node.x, edge.to_node.x], [node.y, edge.to_node.y], 
                   'lightgray', alpha=0.2, linewidth=0.5)
    
    # Plota a rota otimizada
    path = result.path
    for i in range(len(path) - 1):
        ax.plot([path[i].x, path[i+1].x], [path[i].y, path[i+1].y], 
               'red', linewidth=2, alpha=0.7)
        ax.arrow(path[i].x, path[i].y, 
                path[i+1].x - path[i].x, path[i+1].y - path[i].y,
                head_width=0.2, head_length=0.15, fc='red', ec='red')
    
    # Plota nós
    for i, node in enumerate(path):
        color = 'green' if i == 0 else ('red' if i == len(path) - 1 else 'blue')
        ax.plot(node.x, node.y, 'o', markersize=12, color=color)
        ax.text(node.x + 0.1, node.y + 0.1, node.name, fontsize=9, 
               weight='bold' if i == 0 or i == len(path) - 1 else 'normal')
    
    # Legenda
    start_patch = mpatches.Patch(color='green', label='Início')
    end_patch = mpatches.Patch(color='red', label='Fim')
    route_patch = mpatches.Patch(color='blue', label='Pontos Intermediários')
    ax.legend(handles=[start_patch, end_patch, route_patch])
    
    ax.set_xlabel('Coordenada X')
    ax.set_ylabel('Coordenada Y')
    ax.set_title(f"{title}\nDistância: {result.total_distance:.2f}km | "
                f"Tempo: {result.total_time:.1f}min | "
                f"Nós explorados: {result.nodes_explored}")
    ax.grid(True, alpha=0.3)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    if show:
        plt.show()
    else:
        plt.close()


def plot_clusters(graph: Graph, clusters: dict, centroids: List,
                 title: str = "Agrupamento de Entregas (K-Means)",
                 save_path: Optional[str] = None, show: bool = True):
    """
    Visualiza os clusters de entregas.
    """
    fig, ax = plt.subplots(figsize=(12, 10))
    
    colors = plt.cm.tab10(range(len(clusters)))
    
    # Plota nós de cada cluster
    for cluster_id, nodes in clusters.items():
        color = colors[cluster_id % len(colors)]
        for node in nodes:
            ax.plot(node.x, node.y, 'o', markersize=8, color=color, 
                   alpha=0.7, label=f'Cluster {cluster_id}' if node == nodes[0] else '')
    
    # Plota centróides
    for i, (cx, cy) in enumerate(centroids):
        ax.plot(cx, cy, 'X', markersize=15, color='red', 
               markeredgewidth=2, markeredgecolor='black')
        ax.text(cx + 0.2, cy + 0.2, f'Centróide {i}', fontsize=9, 
               weight='bold', color='red')
    
    ax.set_xlabel('Coordenada X')
    ax.set_ylabel('Coordenada Y')
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    if show:
        plt.show()
    else:
        plt.close()

