"""
Script principal para demonstrar o sistema de otimização de rotas.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.graph import Graph, Node, Edge
from src.route_optimizer import RouteOptimizer
from src.clustering import KMeansClustering, find_optimal_k
from src.visualization import plot_route, plot_clusters
from src.data_loader import load_graph_from_csv, load_delivery_points_from_csv


def load_sao_paulo_graph() -> Graph:
    """
    Carrega o grafo com bairros reais de São Paulo.
    """
    try:
        graph = load_graph_from_csv("data/nodes.csv", "data/edges.csv")
        if len(graph.nodes) > 0:
            print(f"✓ Grafo carregado com {len(graph.nodes)} bairros de São Paulo")
            return graph
        else:
            print("⚠ Arquivos CSV vazios, usando grafo de exemplo")
            return create_sample_graph()
    except Exception as e:
        print(f"⚠ Erro ao carregar dados de São Paulo: {e}")
        print("⚠ Usando grafo de exemplo")
        return create_sample_graph()


def create_sample_graph() -> Graph:
    """
    Cria um grafo de exemplo (fallback caso os CSVs não estejam disponíveis).
    """
    graph = Graph()
    
    # Define nós (bairros e pontos de referência)
    nodes_data = [
        ("REST", "Restaurante Sabor Express", 0, 0),
        ("CENTRO", "Centro", 2, 1),
        ("NORTE", "Bairro Norte", 1, 3),
        ("SUL", "Bairro Sul", 1, -2),
        ("LESTE", "Bairro Leste", 4, 1),
        ("OESTE", "Bairro Oeste", -2, 1),
    ]
    
    for node_id, name, x, y in nodes_data:
        graph.add_node(Node(node_id, name, x, y))
    
    # Define arestas (conexões entre bairros)
    edges_data = [
        ("REST", "CENTRO", 2.5, 5),
        ("REST", "NORTE", 3.2, 6),
        ("REST", "SUL", 2.2, 4),
        ("CENTRO", "LESTE", 2.0, 4),
    ]
    
    for from_id, to_id, distance, time in edges_data:
        from_node = graph.get_node(from_id)
        to_node = graph.get_node(to_id)
        if from_node and to_node:
            graph.add_edge(Edge(from_node, to_node, distance, time))
    
    return graph


def demo_single_route():
    """Demonstra busca de rota simples entre dois pontos."""
    print("\n" + "="*60)
    print("DEMONSTRAÇÃO 1: Busca de Rota Simples")
    print("="*60)
    
    graph = load_sao_paulo_graph()
    optimizer = RouteOptimizer(graph)
    
    # Busca rota do restaurante para Pinheiros
    print("\nBuscando rota: Restaurante (Centro) -> Pinheiros")
    result = optimizer.find_route("REST", "PINHEIROS")
    
    if result:
        print(f"\n✓ Rota encontrada!")
        print(f"  Distância total: {result.total_distance:.2f} km")
        print(f"  Tempo estimado: {result.total_time:.1f} minutos")
        print(f"  Nós explorados: {result.nodes_explored}")
        print(f"  Caminho: {' -> '.join([n.name for n in result.path])}")
        
        # Visualiza
        plot_route(graph, result, "Rota: Restaurante (Centro) -> Pinheiros",
                  save_path="outputs/rota_simples.png", show=False)
        print("\n✓ Gráfico salvo em outputs/rota_simples.png")
    else:
        print("✗ Rota não encontrada!")


def demo_algorithm_comparison():
    """Compara os três algoritmos de busca."""
    print("\n" + "="*60)
    print("DEMONSTRAÇÃO 2: Comparação de Algoritmos")
    print("="*60)
    
    graph = load_sao_paulo_graph()
    optimizer = RouteOptimizer(graph)
    
    print("\nComparando algoritmos: REST -> PINHEIROS")
    results = optimizer.compare_algorithms("REST", "PINHEIROS")
    
    print("\nResultados:")
    print("-" * 60)
    print(f"{'Algoritmo':<15} {'Distância':<12} {'Tempo':<10} {'Nós Expl.':<12}")
    print("-" * 60)
    for algo, metrics in results.items():
        print(f"{algo:<15} {metrics['distance']:<12.2f} {metrics['time']:<10.1f} "
              f"{metrics['nodes_explored']:<12}")


def demo_multiple_deliveries():
    """Demonstra otimização de rota com múltiplas entregas."""
    print("\n" + "="*60)
    print("DEMONSTRAÇÃO 3: Rota com Múltiplas Entregas")
    print("="*60)
    
    graph = load_sao_paulo_graph()
    optimizer = RouteOptimizer(graph)
    
    # Carrega pontos de entrega do CSV ou usa lista padrão
    try:
        delivery_points = load_delivery_points_from_csv("data/deliveries.csv")
        if not delivery_points:
            delivery_points = ["VILA_MARIANA", "PINHEIROS", "MOEMA", "JARDINS", "ITAIM_BIBI"]
    except:
        delivery_points = ["VILA_MARIANA", "PINHEIROS", "MOEMA", "JARDINS", "ITAIM_BIBI"]
    
    print(f"\nPontos de entrega: {', '.join(delivery_points)}")
    print("Otimizando rota com clustering...")
    
    order, result = optimizer.optimize_delivery_route(
        "REST", delivery_points, use_clustering=True
    )
    
    print(f"\n✓ Rota otimizada encontrada!")
    print(f"  Ordem de visita: {' -> '.join(order)} -> REST")
    print(f"  Distância total: {result.total_distance:.2f} km")
    print(f"  Tempo total: {result.total_time:.1f} minutos")
    print(f"  Nós explorados: {result.nodes_explored}")
    
    # Visualiza
    plot_route(graph, result, "Rota Otimizada com Múltiplas Entregas",
              save_path="outputs/rota_multiplas_entregas.png", show=False)
    print("\n✓ Gráfico salvo em outputs/rota_multiplas_entregas.png")


def demo_clustering():
    """Demonstra o agrupamento de entregas com K-Means."""
    print("\n" + "="*60)
    print("DEMONSTRAÇÃO 4: Agrupamento de Entregas (K-Means)")
    print("="*60)
    
    graph = load_sao_paulo_graph()
    
    # Carrega pontos de entrega do CSV ou usa lista padrão
    try:
        delivery_ids = load_delivery_points_from_csv("data/deliveries.csv")
        if not delivery_ids:
            delivery_ids = ["VILA_MARIANA", "PINHEIROS", "MOEMA", "JARDINS", 
                          "ITAIM_BIBI", "TATUAPE", "SANTANA", "BUTANTA"]
    except:
        delivery_ids = ["VILA_MARIANA", "PINHEIROS", "MOEMA", "JARDINS", 
                       "ITAIM_BIBI", "TATUAPE", "SANTANA", "BUTANTA"]
    
    # Seleciona pontos de entrega
    delivery_nodes = [graph.get_node(pid) for pid in delivery_ids]
    delivery_nodes = [n for n in delivery_nodes if n]
    
    print(f"\nPontos de entrega: {len(delivery_nodes)}")
    
    # Encontra k ótimo
    optimal_k = find_optimal_k(delivery_nodes, max_k=5)
    print(f"K ótimo sugerido: {optimal_k}")
    
    # Aplica K-Means
    kmeans = KMeansClustering(optimal_k)
    clusters = kmeans.fit(delivery_nodes)
    
    print(f"\n✓ Agrupamento concluído!")
    print(f"  Número de clusters: {optimal_k}")
    print(f"  Inércia: {kmeans.calculate_inertia():.2f}")
    
    for cluster_id, nodes in clusters.items():
        print(f"\n  Cluster {cluster_id}:")
        for node in nodes:
            print(f"    - {node.name}")
    
    # Visualiza
    plot_clusters(graph, clusters, kmeans.get_centroids(),
                 save_path="outputs/clustering.png", show=False)
    print("\n✓ Gráfico salvo em outputs/clustering.png")


def main():
    """Função principal que executa todas as demonstrações."""
    print("\n" + "="*60)
    print("SISTEMA DE OTIMIZAÇÃO DE ROTAS - SABOR EXPRESS")
    print("Bairros de São Paulo - Rotas Inteligentes")
    print("="*60)
    
    # Cria diretório de outputs se não existir
    os.makedirs("outputs", exist_ok=True)
    
    try:
        # Executa demonstrações
        demo_single_route()
        demo_algorithm_comparison()
        demo_multiple_deliveries()
        demo_clustering()
        
        print("\n" + "="*60)
        print("TODAS AS DEMONSTRAÇÕES CONCLUÍDAS!")
        print("="*60)
        print("\nArquivos gerados em outputs/")
        
    except Exception as e:
        print(f"\n✗ Erro durante execução: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

