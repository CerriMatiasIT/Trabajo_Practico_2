import networkx as nx
import matplotlib.pyplot as plt
import math
import random

# Constantes
K1 = 1.0
K2 = 2.0

# ----------------------------------------------------------------------
# 1. Funciones de dibujo
# ----------------------------------------------------------------------
def dibujar_grafo_completo(G, titulo="Grafo de Transporte"):
    """
    Dibuja el grafo con nodos de estaciones (rojo) y puntos (azul).
    Aristas de tranvía: negras gruesas.
    Aristas de hoverboard: grises finas (opcional, puede omitirse si hay muchas).
    """
    plt.figure(figsize=(10, 10))
    pos = nx.get_node_attributes(G, 'pos')
    
    # Separar nodos por tipo
    estaciones = [n for n, attr in G.nodes(data=True) if attr.get('tipo') == 'estacion']
    puntos = [n for n, attr in G.nodes(data=True) if attr.get('tipo') == 'punto']
    
    # Dibujar nodos
    nx.draw_networkx_nodes(G, pos, nodelist=estaciones, node_color='red', node_size=400, label='Estaciones')
    nx.draw_networkx_nodes(G, pos, nodelist=puntos, node_color='blue', node_size=200, label='Puntos')
    
    # Dibujar aristas por tipo (opcional: filtrar hoverboard si es muy denso)
    tranvia_edges = [(u, v) for u, v, d in G.edges(data=True) if d.get('modo') == 'tranvia']
    hover_edges = [(u, v) for u, v, d in G.edges(data=True) if d.get('modo') == 'hoverboard']
    
    nx.draw_networkx_edges(G, pos, edgelist=tranvia_edges, edge_color='black', width=2, label='Tranvía')
    nx.draw_networkx_edges(G, pos, edgelist=hover_edges, edge_color='gray', width=0.5, alpha=0.5, label='Hoverboard')
    
    nx.draw_networkx_labels(G, pos, font_size=8)
    plt.title(titulo)
    plt.axis('equal')
    plt.legend()
    plt.show()

# ----------------------------------------------------------------------
# 2. Creación de grafos (fijos y aleatorios)
# ----------------------------------------------------------------------
def generar_grafo_aleatorio(num_estaciones, num_puntos, prob_conexion_tranvia, ancho=100, alto=100, semilla=None):
    """
    Genera coordenadas aleatorias para estaciones y puntos,
    y conexiones de tranvía aleatorias (con probabilidad prob_conexion_tranvia).
    Retorna (estaciones, puntos, conexiones_tranvia)
    """
    if semilla is not None:
        random.seed(semilla)
    estaciones = []
    for i in range(num_estaciones):
        nombre = f'E{i+1}'
        x = random.uniform(0, ancho)
        y = random.uniform(0, alto)
        estaciones.append((nombre, x, y))
    
    puntos = []
    for i in range(num_puntos):
        nombre = f'P{i+1}'
        x = random.uniform(0, ancho)
        y = random.uniform(0, alto)
        puntos.append((nombre, x, y))
    
    conexiones = []
    for i in range(num_estaciones):
        for j in range(i+1, num_estaciones):
            if random.random() < prob_conexion_tranvia:
                conexiones.append((estaciones[i][0], estaciones[j][0]))
    return estaciones, puntos, conexiones

def crear_grafo_completo(estaciones, puntos, conexiones_tranvia):
    """
    Construye el grafo completo con nodos de estaciones y puntos,
    aristas de tranvía (con peso K2) y aristas de hoverboard (K1 * distancia).
    """
    G = nx.Graph()
    # Agregar estaciones
    for e_id, x, y in estaciones:
        G.add_node(e_id, tipo='estacion', pos=(x, y))
    # Agregar puntos
    for p_id, x, y in puntos:
        G.add_node(p_id, tipo='punto', pos=(x, y))
    # Aristas de tranvía entre estaciones
    for u, v in conexiones_tranvia:
        G.add_edge(u, v, modo='tranvia', peso=K2)
    # Aristas de hoverboard entre cada punto y cada estación
    for p_id, px, py in puntos:
        for e_id, ex, ey in estaciones:
            dist = math.hypot(px - ex, py - ey)
            G.add_edge(p_id, e_id, modo='hoverboard', peso=K1 * dist)
    return G

# ----------------------------------------------------------------------
# 3. Ruta de la camioneta (TSP aproximado)
# ----------------------------------------------------------------------
def ruta_camioneta(estaciones, conexiones_tranvia):
    """
    Calcula la ruta de menor costo para la camioneta que debe visitar todas las estaciones
    usando el grafo de tranvía (solo estaciones). Resuelve TSP con aproximación.
    Retorna ruta (lista de ids) y costo total.
    """
    G_tran = nx.Graph()
    for e_id, _, _ in estaciones:
        G_tran.add_node(e_id)
    for u, v in conexiones_tranvia:
        G_tran.add_edge(u, v, weight=K2)
    
    dist_matrix = dict(nx.all_pairs_dijkstra_path_length(G_tran, weight='weight'))
    G_complete = nx.Graph()
    for e_id, _, _ in estaciones:
        G_complete.add_node(e_id)
    for i, (u, _, _) in enumerate(estaciones):
        for j, (v, _, _) in enumerate(estaciones):
            if i < j:
                w = dist_matrix[u].get(v, float('inf'))
                if w != float('inf'):
                    G_complete.add_edge(u, v, weight=w)
    try:
        ruta = nx.approximation.traveling_salesman_problem(G_complete, cycle=False)
        costo_total = 0.0
        for i in range(len(ruta)-1):
            costo_total += G_complete[ruta[i]][ruta[i+1]]['weight']
        return ruta, costo_total
    except:
        return None, float('inf')

# ----------------------------------------------------------------------
# 4. Procesamiento principal
# ----------------------------------------------------------------------
def procesar_grafo(estaciones, puntos, conexiones_tranvia, nombre, pares_origen_destino, dibujar=True):
    print(f"\n--- {nombre} ---")
    G = crear_grafo_completo(estaciones, puntos, conexiones_tranvia)
    
    # Rutas para pasajeros
    for (orig, dest) in pares_origen_destino:
        try:
            ruta = nx.shortest_path(G, source=orig, target=dest, weight='peso')
            costo = nx.shortest_path_length(G, source=orig, target=dest, weight='peso')
            print(f"  Par {orig} -> {dest}: costo = {costo:.2f}, ruta: {ruta}")
        except nx.NetworkXNoPath:
            print(f"  Par {orig} -> {dest}: No hay ruta posible")
    
    # Ruta camioneta
    ruta_cam, costo_cam = ruta_camioneta(estaciones, conexiones_tranvia)
    if ruta_cam:
        print(f"  Ruta camioneta (visita todas las estaciones): {ruta_cam}")
        print(f"  Costo total: {costo_cam:.2f}")
    else:
        print("  No se pudo encontrar ruta para la camioneta (grafo de tranvía no conexo?)")
    
    if dibujar:
        dibujar_grafo_completo(G, titulo=nombre)

# ----------------------------------------------------------------------
# 5. Ejemplos de uso
# ----------------------------------------------------------------------
if __name__ == "__main__":
    # Ejemplo 1: datos fijos (los mismos de antes)
    estaciones1 = [('A', 20, 80), ('B', 40, 60), ('C', 60, 70), ('D', 50, 30), ('E', 30, 20)]
    puntos1 = [('P1', 10, 90), ('P2', 50, 90), ('P3', 70, 80), ('P4', 80, 50), ('P5', 70, 20), ('P6', 40, 10), ('P7', 20, 40), ('P8', 10, 50)]
    conexiones1 = [('A', 'B'), ('A', 'C'), ('B', 'C'), ('B', 'D'), ('C', 'E'), ('D', 'E')]
    pares1 = [('P1','P5'), ('P2','P6'), ('P3','P7')]
    procesar_grafo(estaciones1, puntos1, conexiones1, "Grafo 1 - Ciudad Fija", pares1, dibujar=True)
    
    seed = 10
    # Ejemplo 2: datos aleatorios (5 estaciones, 8 puntos, 30% de conexiones)
    estaciones_alea, puntos_alea, conexiones_alea = generar_grafo_aleatorio(5, 8, 0.3, ancho=100, alto=100, semilla=seed)
    # Generamos algunos pares origen-destino a partir de los puntos generados
    pares_alea = [(puntos_alea[0][0], puntos_alea[3][0]), (puntos_alea[1][0], puntos_alea[5][0]), (puntos_alea[2][0], puntos_alea[7][0])]
    procesar_grafo(estaciones_alea, puntos_alea, conexiones_alea, f"Grafo Aleatorio (semilla {seed})", pares_alea, dibujar=True)