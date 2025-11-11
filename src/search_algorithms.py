"""
Implementação de algoritmos de busca para encontrar caminhos no grafo.
Inclui BFS, DFS e A* (com heurística).
"""

from typing import List, Tuple, Optional, Dict
from collections import deque
import heapq
from src.graph import Graph, Node


class SearchResult:
    """Resultado de uma busca, contendo o caminho e métricas."""
    
    def __init__(self, path: List[Node], total_distance: float, 
                 total_time: float, nodes_explored: int):
        self.path = path
        self.total_distance = total_distance
        self.total_time = total_time
        self.nodes_explored = nodes_explored
    
    def __repr__(self):
        return (f"SearchResult(path_length={len(self.path)}, "
                f"distance={self.total_distance:.2f}km, "
                f"time={self.total_time:.1f}min, "
                f"explored={self.nodes_explored} nodes)")


class BFS:
    """Busca em Largura (Breadth-First Search)."""
    
    @staticmethod
    def search(graph: Graph, start_id: str, goal_id: str) -> Optional[SearchResult]:
        """
        Busca o caminho mais curto em termos de número de arestas usando BFS.
        """
        if start_id == goal_id:
            start_node = graph.get_node(start_id)
            return SearchResult([start_node], 0.0, 0.0, 1)
        
        queue = deque([(start_id, [start_id])])
        visited = {start_id}
        nodes_explored = 0
        
        while queue:
            current_id, path = queue.popleft()
            nodes_explored += 1
            
            neighbors = graph.get_neighbors(current_id)
            for neighbor, distance, time in neighbors:
                if neighbor.id == goal_id:
                    # Encontrou o destino
                    final_path = [graph.get_node(nid) for nid in path] + [neighbor]
                    # Calcula distância e tempo total percorrendo o caminho
                    total_dist = distance
                    total_time = time
                    for i in range(len(path) - 1):
                        path_neighbors = graph.get_neighbors(path[i])
                        for n, d, t in path_neighbors:
                            if n.id == path[i + 1]:
                                total_dist += d
                                total_time += t
                                break
                    return SearchResult(final_path, total_dist, total_time, nodes_explored)
                
                if neighbor.id not in visited:
                    visited.add(neighbor.id)
                    queue.append((neighbor.id, path + [neighbor.id]))
        
        return None  # Caminho não encontrado


class DFS:
    """Busca em Profundidade (Depth-First Search)."""
    
    @staticmethod
    def search(graph: Graph, start_id: str, goal_id: str, 
               max_depth: int = 50) -> Optional[SearchResult]:
        """
        Busca usando DFS com limite de profundidade para evitar loops infinitos.
        """
        if start_id == goal_id:
            start_node = graph.get_node(start_id)
            return SearchResult([start_node], 0.0, 0.0, 1)
        
        stack = [(start_id, [start_id], 0)]
        visited = set()
        nodes_explored = 0
        
        while stack:
            current_id, path, depth = stack.pop()
            
            if depth > max_depth:
                continue
            
            if current_id in visited:
                continue
            visited.add(current_id)
            nodes_explored += 1
            
            if current_id == goal_id:
                # Encontrou o destino
                final_path = [graph.get_node(nid) for nid in path]
                # Calcula distância e tempo total percorrendo o caminho
                total_dist = 0.0
                total_time = 0.0
                for i in range(len(path) - 1):
                    neighbors = graph.get_neighbors(path[i])
                    found = False
                    for n, d, t in neighbors:
                        if n.id == path[i + 1]:
                            total_dist += d
                            total_time += t
                            found = True
                            break
                    if not found:
                        # Se não encontrou conexão, retorna None
                        return None
                return SearchResult(final_path, total_dist, total_time, nodes_explored)
            
            neighbors = graph.get_neighbors(current_id)
            for neighbor, distance, time in neighbors:
                if neighbor.id not in visited:
                    stack.append((neighbor.id, path + [neighbor.id], depth + 1))
        
        return None


class AStar:
    """Algoritmo A* com heurística de distância euclidiana."""
    
    @staticmethod
    def search(graph: Graph, start_id: str, goal_id: str) -> Optional[SearchResult]:
        """
        Busca o caminho ótimo usando A*.
        f(n) = g(n) + h(n), onde:
        - g(n) = custo do caminho do início até n
        - h(n) = heurística (distância euclidiana de n até o objetivo)
        """
        start_node = graph.get_node(start_id)
        goal_node = graph.get_node(goal_id)
        
        if not start_node or not goal_node:
            return None
        
        if start_id == goal_id:
            return SearchResult([start_node], 0.0, 0.0, 1)
        
        # Fila de prioridade: (f_score, g_score, node_id, path)
        open_set = [(0, 0, start_id, [start_id])]
        g_scores: Dict[str, float] = {start_id: 0}
        f_scores: Dict[str, float] = {start_id: graph.calculate_heuristic(start_node, goal_node)}
        nodes_explored = 0
        
        while open_set:
            current_f, current_g, current_id, path = heapq.heappop(open_set)
            nodes_explored += 1
            
            if current_id == goal_id:
                # Reconstrói o caminho
                final_path = [graph.get_node(nid) for nid in path]
                total_dist = 0.0
                total_time = 0.0
                for i in range(len(path) - 1):
                    neighbors = graph.get_neighbors(path[i])
                    for n, d, t in neighbors:
                        if n.id == path[i + 1]:
                            total_dist += d
                            total_time += t
                            break
                return SearchResult(final_path, total_dist, total_time, nodes_explored)
            
            neighbors = graph.get_neighbors(current_id)
            for neighbor, distance, time in neighbors:
                tentative_g = current_g + distance
                
                # Se encontrou um caminho melhor para este vizinho
                if neighbor.id not in g_scores or tentative_g < g_scores[neighbor.id]:
                    g_scores[neighbor.id] = tentative_g
                    h = graph.calculate_heuristic(neighbor, goal_node)
                    f_scores[neighbor.id] = tentative_g + h
                    heapq.heappush(open_set, (tentative_g + h, tentative_g, 
                                            neighbor.id, path + [neighbor.id]))
        
        return None  # Caminho não encontrado

