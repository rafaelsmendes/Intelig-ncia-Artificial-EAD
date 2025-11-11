"""
Módulo para carregar dados de arquivos CSV.
"""

import csv
from typing import List
from src.graph import Graph, Node, Edge


def load_graph_from_csv(nodes_file: str, edges_file: str) -> Graph:
    """
    Carrega um grafo a partir de arquivos CSV.
    
    Formato esperado:
    - nodes_file: id,name,x,y
    - edges_file: from_id,to_id,distance_km,time_minutes
    """
    graph = Graph()
    
    # Carrega nós
    try:
        with open(nodes_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                node = Node(
                    id=row['id'],
                    name=row['name'],
                    x=float(row['x']),
                    y=float(row['y'])
                )
                graph.add_node(node)
    except FileNotFoundError:
        print(f"Arquivo de nós não encontrado: {nodes_file}")
        return graph
    except Exception as e:
        print(f"Erro ao carregar nós: {e}")
        return graph
    
    # Carrega arestas
    try:
        with open(edges_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                from_node = graph.get_node(row['from_id'])
                to_node = graph.get_node(row['to_id'])
                if from_node and to_node:
                    distance = float(row.get('distance_km', 0))
                    time = float(row.get('time_minutes', 0)) if 'time_minutes' in row else None
                    edge = Edge(from_node, to_node, distance, time)
                    graph.add_edge(edge)
    except FileNotFoundError:
        print(f"Arquivo de arestas não encontrado: {edges_file}")
    except Exception as e:
        print(f"Erro ao carregar arestas: {e}")
    
    return graph


def load_delivery_points_from_csv(file_path: str) -> List[str]:
    """
    Carrega lista de pontos de entrega de um arquivo CSV.
    
    Formato esperado: id
    """
    delivery_points = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                delivery_points.append(row['id'])
    except FileNotFoundError:
        print(f"Arquivo de entregas não encontrado: {file_path}")
    except Exception as e:
        print(f"Erro ao carregar entregas: {e}")
    
    return delivery_points

