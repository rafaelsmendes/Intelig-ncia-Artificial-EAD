"""
Módulo principal que integra todos os componentes para otimizar rotas de entrega.
"""

from typing import List, Tuple, Optional
from src.graph import Graph, Node
from src.search_algorithms import AStar, BFS, DFS, SearchResult
from src.clustering import KMeansClustering, find_optimal_k


class RouteOptimizer:
    """Sistema completo de otimização de rotas de entrega."""
    
    def __init__(self, graph: Graph):
        self.graph = graph
        self.algorithm = AStar  # Algoritmo padrão
    
    def set_algorithm(self, algorithm_name: str):
        """Define o algoritmo de busca a ser usado."""
        algorithms = {
            'astar': AStar,
            'bfs': BFS,
            'dfs': DFS
        }
        if algorithm_name.lower() in algorithms:
            self.algorithm = algorithms[algorithm_name.lower()]
        else:
            raise ValueError(f"Algoritmo desconhecido: {algorithm_name}")
    
    def find_route(self, start_id: str, end_id: str) -> Optional[SearchResult]:
        """
        Encontra a melhor rota entre dois pontos.
        """
        return self.algorithm.search(self.graph, start_id, end_id)
    
    def optimize_delivery_route(self, start_id: str, delivery_points: List[str],
                                use_clustering: bool = True, 
                                num_clusters: Optional[int] = None) -> Tuple[List[str], SearchResult]:
        """
        Otimiza uma rota que passa por múltiplos pontos de entrega.
        
        Args:
            start_id: ID do ponto de partida (restaurante)
            delivery_points: Lista de IDs dos pontos de entrega
            use_clustering: Se True, agrupa entregas próximas
            num_clusters: Número de clusters (se None, calcula automaticamente)
        
        Returns:
            Tupla (ordem_otimizada, resultado_da_busca)
        """
        if not delivery_points:
            start_node = self.graph.get_node(start_id)
            return [start_id], SearchResult([start_node], 0.0, 0.0, 1)
        
        if use_clustering and len(delivery_points) > 3:
            # Agrupa entregas próximas
            delivery_nodes = [self.graph.get_node(pid) for pid in delivery_points 
                            if self.graph.get_node(pid)]
            
            if num_clusters is None:
                num_clusters = find_optimal_k(delivery_nodes, max_k=min(5, len(delivery_nodes)))
            
            kmeans = KMeansClustering(num_clusters)
            clusters = kmeans.fit(delivery_nodes)
            
            # Ordena clusters por proximidade ao ponto de partida
            start_node = self.graph.get_node(start_id)
            cluster_order = self._order_clusters_by_proximity(start_node, clusters, kmeans)
            
            # Constrói a rota visitando cada cluster
            optimized_order = [start_id]
            total_path = [start_node]
            total_distance = 0.0
            total_time = 0.0
            nodes_explored = 0
            
            current_position = start_id
            
            for cluster_id in cluster_order:
                cluster_nodes = clusters[cluster_id]
                if not cluster_nodes:
                    continue
                
                # Ordena nós dentro do cluster por proximidade
                cluster_order_internal = self._nearest_neighbor_route(
                    current_position, [n.id for n in cluster_nodes]
                )
                
                # Adiciona nós do cluster à rota
                for node_id in cluster_order_internal:
                    if node_id not in optimized_order:
                        result = self.find_route(current_position, node_id)
                        if result:
                            total_path.extend(result.path[1:])  # Evita duplicar o primeiro nó
                            total_distance += result.total_distance
                            total_time += result.total_time
                            nodes_explored += result.nodes_explored
                            optimized_order.append(node_id)
                            current_position = node_id
            
            # Retorna ao ponto de partida
            result = self.find_route(current_position, start_id)
            if result:
                total_path.extend(result.path[1:])
                total_distance += result.total_distance
                total_time += result.total_time
                nodes_explored += result.nodes_explored
            
            return optimized_order, SearchResult(total_path, total_distance, 
                                                total_time, nodes_explored)
        else:
            # Usa algoritmo de nearest neighbor simples
            optimized_order = self._nearest_neighbor_route(start_id, delivery_points)
            
            # Constrói a rota completa
            total_path = [self.graph.get_node(start_id)]
            total_distance = 0.0
            total_time = 0.0
            nodes_explored = 0
            current_position = start_id
            
            for next_point in optimized_order[1:]:
                result = self.find_route(current_position, next_point)
                if result:
                    total_path.extend(result.path[1:])
                    total_distance += result.total_distance
                    total_time += result.total_time
                    nodes_explored += result.nodes_explored
                    current_position = next_point
            
            # Retorna ao ponto de partida
            result = self.find_route(current_position, start_id)
            if result:
                total_path.extend(result.path[1:])
                total_distance += result.total_distance
                total_time += result.total_time
                nodes_explored += result.nodes_explored
            
            return optimized_order, SearchResult(total_path, total_distance, 
                                                total_time, nodes_explored)
    
    def _nearest_neighbor_route(self, start_id: str, 
                                points: List[str]) -> List[str]:
        """
        Algoritmo Nearest Neighbor: sempre vai para o ponto mais próximo não visitado.
        """
        if not points:
            return [start_id]
        
        route = [start_id]
        unvisited = set(points)
        current = start_id
        
        while unvisited:
            nearest = None
            min_distance = float('inf')
            
            for point_id in unvisited:
                result = self.find_route(current, point_id)
                if result and result.total_distance < min_distance:
                    min_distance = result.total_distance
                    nearest = point_id
            
            if nearest:
                route.append(nearest)
                unvisited.remove(nearest)
                current = nearest
            else:
                break
        
        return route
    
    def _order_clusters_by_proximity(self, start_node: Node, 
                                     clusters: dict, 
                                     kmeans: KMeansClustering) -> List[int]:
        """
        Ordena clusters por proximidade ao ponto de partida.
        """
        cluster_distances = []
        for cluster_id, nodes in clusters.items():
            if not nodes:
                continue
            centroid = kmeans.centroids[cluster_id]
            distance = start_node.distance_to(Node("", "", centroid[0], centroid[1]))
            cluster_distances.append((distance, cluster_id))
        
        cluster_distances.sort()
        return [cid for _, cid in cluster_distances]
    
    def compare_algorithms(self, start_id: str, end_id: str) -> dict:
        """
        Compara os três algoritmos de busca para uma mesma rota.
        """
        results = {}
        
        for algo_name in ['AStar', 'BFS', 'DFS']:
            self.set_algorithm(algo_name.lower())
            result = self.find_route(start_id, end_id)
            if result:
                results[algo_name] = {
                    'distance': result.total_distance,
                    'time': result.total_time,
                    'nodes_explored': result.nodes_explored,
                    'path_length': len(result.path)
                }
        
        return results

