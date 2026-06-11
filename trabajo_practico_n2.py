import networkx as nx
import matplotlib.pyplot as plt

# =====================================================================
# CONSTANTES DEL PROBLEMA
# =====================================================================
K1 = 150  # Costo por km en Hoverboard
K2 = 300  # Costo por tramo de Tranvía

def resolver_sistema_transporte(nodos_estaciones, conexiones_tranvia, conexiones_hoverboard, consultas_viaje, posiciones, nombre_grafo):
    """
    Modela la red combinada, resuelve las rutas de pasajeros mediante Dijkstra 
    y calcula el recorrido de mantenimiento de la camioneta.
    """
    # Creamos un grafo no dirigido (Graph) ya que los trayectos son bidireccionales
    G = nx.Graph()
    
    # 1. Carga de Aristas de Tranvía (Nodos Principales) -> Peso fijo = K2
    for u, v in conexiones_tranvia:
        G.add_edge(u, v, weight=K2, tipo='tranvia')
        
    # 2. Carga de Aristas de Hoverboard (Nodos Secundarios a Principales) -> Peso = K1 * km
    for u, v, km in conexiones_hoverboard:
        costo_hb = K1 * km
        G.add_edge(u, v, weight=costo_hb, tipo='hoverboard')
        
    print(f"\n==================================================")
    print(f" EJECUTANDO ESCENARIO: {nombre_grafo}")
    print(f"==================================================")
    
    # -----------------------------------------------------------------
    # DETECCION DE CAMINO MAS CORTO (PASAJEROS)
    # -----------------------------------------------------------------
    print("\n--- 1. RUTAS DE MENOR COSTO (DIJKSTRA) ---")
    for orig, dest in consultas_viaje:
        try:
            # En base al peso calculado de la arista, Dijkstra encuentra la combinación más barata
            camino = nx.shortest_path(G, source=orig, target=dest, weight='weight')
            costo_total = nx.shortest_path_length(G, source=orig, target=dest, weight='weight')
            
            print(f"• Viaje: {orig} -> {dest}")
            print(f"  Ruta óptima: {' -> '.join(camino)}")
            print(f"  Costo total a abonar: ${costo_total:.2f}")
        except nx.NetworkXNoPath:
            print(f"• Error: No existe un camino posible entre {orig} y {dest}")

    # -----------------------------------------------------------------
    # RUTA DE LA CAMIONETA (MANTENIMIENTO ESTACIONES)
    # -----------------------------------------------------------------
    print("\n--- 2. RUTA DE LA CAMIONETA DE MANTENIMIENTO ---")
    # Al igual que en el TP anterior, extraemos el subgrafo que solo contiene estaciones
    subgrafo_estaciones = G.subgraph(nodos_estaciones)
    try:
        # Resolvemos mediante una aproximación del problema del viajante (TSP)
        ruta_camioneta = nx.approximation.traveling_salesperson_problem(subgrafo_estaciones, weight='weight')
        costo_camioneta = sum(G[ruta_camioneta[i]][ruta_camioneta[i+1]]['weight'] for i in range(len(ruta_camioneta)-1))
        
        print(f"El camión de servicio recorrerá las estaciones en este orden:")
        print(f"  {' -> '.join(ruta_camioneta)}")
        print(f"  Costo total del tramo de mantenimiento: ${costo_camioneta:.2f}")
    except Exception:
        print("Aviso: No se pudo generar un circuito cerrado completo para las estaciones provistas.")

    # -----------------------------------------------------------------
    # VISUALIZACIÓN DEL GRAFO (Siguiendo la estética de su TP)
    # -----------------------------------------------------------------
    plt.figure(figsize=(9, 7))
    
    # Generamos el mapa de colores para diferenciar principales de secundarios
    mapa_color = []
    for nodo in G.nodes():
        if nodo in nodos_estaciones:
            mapa_color.append('lightblue')  # Estaciones (Nodos Principales)
        else:
            mapa_color.append('salmon')     # Orígenes/Destinos (Nodos Secundarios)
            
    # Dibujamos los nodos utilizando las posiciones fijas que le pasamos
    nx.draw_networkx_nodes(G, posiciones, node_color=mapa_color, node_size=600, edgecolors='gray')
    
    # Filtramos y dibujamos las aristas por tipo para que cambie el grosor/estilo
    aristas_tr = [(u, v) for u, v, d in G.edges(data=True) if d['tipo'] == 'tranvia']
    aristas_hb = [(u, v) for u, v, d in G.edges(data=True) if d['tipo'] == 'hoverboard']
    
    nx.draw_networkx_edges(G, posiciones, edgelist=aristas_tr, width=3, edge_color='blue', label='Vías Tranvía')
    nx.draw_networkx_edges(G, posiciones, edgelist=aristas_hb, width=1.5, edge_color='green', style='dashed', label='Hoverboard')
    
    # Añadimos nombres y costos sobre los arcos
    nx.draw_networkx_labels(G, posiciones, font_size=9, font_weight='bold')
    labels_pesos = nx.get_edge_attributes(G, 'weight')
    nx.draw_networkx_edge_labels(G, posiciones, edge_labels=labels_pesos, font_size=8)
    
    plt.title(f"Visualización del {nombre_grafo}")
    plt.legend(loc='upper left')
    plt.axis('off')
    plt.tight_layout()
    plt.show()

# =====================================================================
# LOTE DE PRUEBAS 1: Red Lineal Urbana
# =====================================================================
estaciones_1 = ['Estacion_Centro', 'Estacion_Norte', 'Estacion_Oeste']
usuarios_1 = ['Casa_Lucas', 'Trabajo_Lucas', 'Casa_Ezequiel', 'Facultad_UNO']

tranvia_1 = [
    ('Estacion_Centro', 'Estacion_Norte'), 
    ('Estacion_Norte', 'Estacion_Oeste')
]

hoverboard_1 = [
    ('Casa_Lucas', 'Estacion_Centro', 1.2),
    ('Trabajo_Lucas', 'Estacion_Norte', 0.5),
    ('Casa_Ezequiel', 'Estacion_Norte', 2.1),
    ('Facultad_UNO', 'Estacion_Oeste', 1.0)
]

viajes_1 = [
    ('Casa_Lucas', 'Facultad_UNO'),  # Recorrido largo pasando por todas las estaciones
    ('Casa_Ezequiel', 'Trabajo_Lucas'), # Corto (misma estación de transbordo)
    ('Casa_Lucas', 'Trabajo_Lucas')   # Dos tramos de hoverboard y una estación
]

posiciones_1 = {
    'Estacion_Centro': (2, 4), 'Estacion_Norte': (5, 4), 'Estacion_Oeste': (8, 4),
    'Casa_Lucas': (1, 6), 'Trabajo_Lucas': (4, 2), 'Casa_Ezequiel': (6, 6), 'Facultad_UNO': (9, 2)
}

resolver_sistema_transporte(estaciones_1, tranvia_1, hoverboard_1, viajes_1, posiciones_1, "Grafo 1: Red Lineal")


# =====================================================================
# LOTE DE PRUEBAS 2: Red en Triángulo (Interconectada)
# =====================================================================
estaciones_2 = ['Estacion_Plaza', 'Estacion_Puerto', 'Estacion_Suburbio']
usuarios_2 = ['Terminal_Omnibus', 'Shopping_Centro', 'Barrio_Residencial']

tranvia_2 = [
    ('Estacion_Plaza', 'Estacion_Puerto'),
    ('Estacion_Puerto', 'Estacion_Suburbio'),
    ('Estacion_Suburbio', 'Estacion_Plaza')
]

hoverboard_2 = [
    ('Terminal_Omnibus', 'Estacion_Plaza', 0.4),
    ('Shopping_Centro', 'Estacion_Puerto', 1.5),
    ('Barrio_Residencial', 'Estacion_Suburbio', 3.2)
]

viajes_2 = [
    ('Terminal_Omnibus', 'Shopping_Centro'),
    ('Shopping_Centro', 'Barrio_Residencial'),
    ('Barrio_Residencial', 'Terminal_Omnibus')
]

posiciones_2 = {
    'Estacion_Plaza': (5, 7), 'Estacion_Puerto': (8, 3), 'Estacion_Suburbio': (2, 3),
    'Terminal_Omnibus': (5, 9), 'Shopping_Centro': (10, 2), 'Barrio_Residencial': (0, 2)
}

resolver_sistema_transporte(estaciones_2, tranvia_2, hoverboard_2, viajes_2, posiciones_2, "Grafo 2: Red Triangular")