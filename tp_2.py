import networkx as nx

K1 = 1.0
K2 = 2.0

estaciones = [
        ('A', 20, 80),
        ('B', 40, 60),
        ('C', 60, 70),
        ('D', 50, 30),
        ('E', 30, 20)
    ]
puntos = [
        ('P1', 10, 90),
        ('P2', 50, 90),
        ('P3', 70, 80),
        ('P4', 80, 50),
        ('P5', 70, 20),
        ('P6', 40, 10),
        ('P7', 20, 40),
        ('P8', 10, 50)
    ]
conexiones_tranvia = [
        ('A', 'B'),
        ('A', 'C'),
        ('B', 'C'),
        ('B', 'D'),
        ('C', 'E'),
        ('D', 'E'),
    ]

G_Tranvia = nx.Graph()
Origen_Destino = nx.Graph()

for id_, x, y in estaciones:
    G_Tranvia.add_node(id_, pos=(x, y))

for u, v in conexiones_tranvia:
    G_Tranvia.add_edge(u, v, weight=1)

print("Nodos:", G_Tranvia.nodes())
print("Aristas:", G_Tranvia.edges(data=True))