import presentation
from collections import deque
from itertools import combinations
from pi1tools import *

class SimplicialComplex:
    def __init__(self, triangles, extra_edges=()):
        tri = set()
        for t in triangles:
            if len(t) != 3:
                raise ValueError(f"Triangle {t} needs exactly 3 distinct vertices.")
            tri.add(tuple(sorted(t)))

        edges = set()
        for t in tri:
            edges.add(combinations(t,2))
        for e in extra_edges:
            if len(e) != 2:
                raise ValueError(f"Edge {e} needs exactly 2 distinct vertices.")
            edges.add(tuple(sorted(e)))

        self.triangles = sorted(tri)
        self.edges = sorted(edges)
        self.vertices = sorted({v for e in edges for v in e})

    def _adjacency(self):
        adj = {v: set() for v in self.vertices}
        if self.edges == set():
            return adj
        for e in self.edges:
            adj[e[0]].add(e[1])
            adj[e[1]].add(e[0])
        return adj

    def is_connected(self):
        visited = [False]*len(self.vertices)
        q = deque()
        res = []
        adj = self._adjacency()

        if not self.vertices:
            return True

        #BFS for first connected component
        root = self.vertices[0]
        visited[root] = True
        q.append(root)
        while q:
            current = q.popleft()
            res.add(current)

            for n in adj[current]:
                if not visited[n]:
                    visited[n] = True
                    q.append(n)
        return len(res) == len(self.vertices)

    def spanning_tree(self):
        
