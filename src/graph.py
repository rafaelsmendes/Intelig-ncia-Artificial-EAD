"""
Módulo de representação de grafo para o sistema de otimização de rotas.
Representa a cidade como um grafo onde nós são locais e arestas são ruas.
"""

from typing import Dict, List, Tuple, Optional
import math


class Node:
    """Representa um nó no grafo (local de entrega ou ponto de referência)."""
    
    def __init__(self, id: str, name: str, x: float, y: float):
        self.id = id
        self.name = name
        self.x = x  # Coordenada X
        self.y = y  # Coordenada Y
    
    def __repr__(self):
        return f"Node({self.id}: {self.name})"
    
    def distance_to(self, other: 'Node') -> float:
        """Calcula a distância euclidiana até outro nó."""
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)


class Edge:
    """Representa uma aresta no grafo (rua conectando dois locais)."""
    
    def __init__(self, from_node: Node, to_node: Node, weight: float, 
                 time_minutes: Optional[float] = None):
        self.from_node = from_node
        self.to_node = to_node
        self.weight = weight  # Distância em km
        # Tempo estimado em minutos (se não fornecido, calcula baseado na distância)
        self.time_minutes = time_minutes if time_minutes else weight * 2
    
    def __repr__(self):
        return f"Edge({self.from_node.id} -> {self.to_node.id}: {self.weight:.2f}km)"


class Graph:
    """Grafo não direcionado representando a cidade e suas conexões."""
    
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.edges: Dict[str, List[Edge]] = {}  # Adjacência: node_id -> [edges]
    
    def add_node(self, node: Node):
        """Adiciona um nó ao grafo."""
        self.nodes[node.id] = node
        if node.id not in self.edges:
            self.edges[node.id] = []
    
    def add_edge(self, edge: Edge):
        """Adiciona uma aresta ao grafo (bidirecional)."""
        # Adiciona aresta em ambas as direções
        self.edges[edge.from_node.id].append(edge)
        if edge.to_node.id not in self.edges:
            self.edges[edge.to_node.id] = []
        # Cria aresta reversa
        reverse_edge = Edge(edge.to_node, edge.from_node, edge.weight, edge.time_minutes)
        self.edges[edge.to_node.id].append(reverse_edge)
    
    def get_neighbors(self, node_id: str) -> List[Tuple[Node, float, float]]:
        """
        Retorna os vizinhos de um nó com seus pesos.
        Retorna: Lista de tuplas (nó_vizinho, distância, tempo)
        """
        if node_id not in self.edges:
            return []
        
        neighbors = []
        for edge in self.edges[node_id]:
            neighbors.append((edge.to_node, edge.weight, edge.time_minutes))
        return neighbors
    
    def get_node(self, node_id: str) -> Optional[Node]:
        """Retorna um nó pelo ID."""
        return self.nodes.get(node_id)
    
    def get_all_nodes(self) -> List[Node]:
        """Retorna todos os nós do grafo."""
        return list(self.nodes.values())
    
    def calculate_heuristic(self, node1: Node, node2: Node) -> float:
        """
        Heurística para A*: distância euclidiana em linha reta.
        É admissível pois nunca superestima a distância real.
        """
        return node1.distance_to(node2)
    
    def visualize_graph(self) -> str:
        """Retorna uma representação textual do grafo."""
        output = "Grafo da Cidade:\n"
        output += "=" * 50 + "\n"
        for node_id, edges_list in self.edges.items():
            node = self.nodes[node_id]
            output += f"\n{node.name} ({node_id}):\n"
            for edge in edges_list:
                output += f"  -> {edge.to_node.name} ({edge.weight:.2f}km, {edge.time_minutes:.1f}min)\n"
        return output

