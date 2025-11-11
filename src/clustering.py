"""
Módulo de clustering para agrupar entregas próximas usando K-Means.
"""

from typing import List, Tuple, Dict
import random
import math
from src.graph import Node, Graph


class KMeansClustering:
    """Implementação do algoritmo K-Means para agrupar pontos de entrega."""
    
    def __init__(self, k: int, max_iterations: int = 100, tolerance: float = 0.001):
        self.k = k
        self.max_iterations = max_iterations
        self.tolerance = tolerance
        self.centroids: List[Tuple[float, float]] = []
        self.clusters: Dict[int, List[Node]] = {}
    
    def _initialize_centroids(self, nodes: List[Node]):
        """Inicializa os centróides aleatoriamente."""
        if len(nodes) < self.k:
            self.k = len(nodes)
        
        # Seleciona k nós aleatórios como centróides iniciais
        selected = random.sample(nodes, self.k)
        self.centroids = [(node.x, node.y) for node in selected]
    
    def _euclidean_distance(self, point1: Tuple[float, float], 
                           point2: Tuple[float, float]) -> float:
        """Calcula distância euclidiana entre dois pontos."""
        return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def _assign_clusters(self, nodes: List[Node]):
        """Atribui cada nó ao cluster mais próximo."""
        self.clusters = {i: [] for i in range(self.k)}
        
        for node in nodes:
            distances = [
                self._euclidean_distance((node.x, node.y), centroid)
                for centroid in self.centroids
            ]
            closest_cluster = distances.index(min(distances))
            self.clusters[closest_cluster].append(node)
    
    def _update_centroids(self) -> bool:
        """
        Atualiza os centróides baseado na média dos pontos em cada cluster.
        Retorna True se houve mudança significativa.
        """
        new_centroids = []
        changed = False
        
        for cluster_id, nodes in self.clusters.items():
            if not nodes:
                # Se o cluster está vazio, mantém o centróide anterior
                new_centroids.append(self.centroids[cluster_id])
                continue
            
            # Calcula a média das coordenadas
            avg_x = sum(node.x for node in nodes) / len(nodes)
            avg_y = sum(node.y for node in nodes) / len(nodes)
            new_centroid = (avg_x, avg_y)
            new_centroids.append(new_centroid)
            
            # Verifica se houve mudança significativa
            if self._euclidean_distance(new_centroid, self.centroids[cluster_id]) > self.tolerance:
                changed = True
        
        self.centroids = new_centroids
        return changed
    
    def fit(self, nodes: List[Node]) -> Dict[int, List[Node]]:
        """
        Executa o algoritmo K-Means.
        Retorna um dicionário mapeando cluster_id -> lista de nós.
        """
        if not nodes:
            return {}
        
        # Inicializa centróides
        self._initialize_centroids(nodes)
        
        # Iterações do algoritmo
        for iteration in range(self.max_iterations):
            # Atribui nós aos clusters
            self._assign_clusters(nodes)
            
            # Atualiza centróides
            changed = self._update_centroids()
            
            # Se não houve mudança significativa, convergiu
            if not changed:
                break
        
        return self.clusters
    
    def get_clusters(self) -> Dict[int, List[Node]]:
        """Retorna os clusters finais."""
        return self.clusters
    
    def get_centroids(self) -> List[Tuple[float, float]]:
        """Retorna as coordenadas dos centróides."""
        return self.centroids
    
    def calculate_inertia(self) -> float:
        """
        Calcula a inércia (soma das distâncias ao quadrado de cada ponto ao seu centróide).
        Métrica usada para avaliar a qualidade do clustering.
        """
        inertia = 0.0
        for cluster_id, nodes in self.clusters.items():
            centroid = self.centroids[cluster_id]
            for node in nodes:
                distance = self._euclidean_distance((node.x, node.y), centroid)
                inertia += distance ** 2
        return inertia


def find_optimal_k(nodes: List[Node], max_k: int = 10) -> int:
    """
    Encontra o número ótimo de clusters usando o método do cotovelo (elbow method).
    Retorna o k recomendado.
    """
    if len(nodes) <= 1:
        return 1
    
    inertias = []
    k_values = list(range(1, min(max_k + 1, len(nodes) + 1)))
    
    for k in k_values:
        kmeans = KMeansClustering(k)
        kmeans.fit(nodes)
        inertia = kmeans.calculate_inertia()
        inertias.append(inertia)
    
    # Método do cotovelo simplificado: encontra onde a redução de inércia diminui
    # Na prática, pode retornar um k razoável baseado no tamanho dos dados
    if len(inertias) < 3:
        return k_values[0]
    
    # Calcula a taxa de redução
    reductions = []
    for i in range(1, len(inertias)):
        reduction = inertias[i-1] - inertias[i]
        reductions.append(reduction)
    
    # Encontra o maior "salto" na redução
    if reductions:
        max_reduction_idx = reductions.index(max(reductions))
        optimal_k = k_values[max_reduction_idx + 1]
    else:
        optimal_k = k_values[0]
    
    return optimal_k

