from collections import deque

graph = {
    'A': ['B', 'C'],
    'B': ['A', 'D', 'E'],
    'C': ['A', 'F'],
    'D': ['B', 'G'],
    'E': ['B', 'G', 'H'],
    'F': ['C', 'H'],
    'G': ['D', 'E', 'I'],
    'H': ['E', 'F', 'I'],
    'I': ['G', 'H', 'J'],
    'J': ['I'],
    'K': ['L'],
    'L': ['K'],
}

def create_graph(grid):
    h = len(grid)
    w = len(grid[0])
    graph = {}
    for y in range(h):
        for x in range(w):
            neighbors = []
            if grid[y][x] & 1 == 0:
                neighbors.append((x, y - 1))
            if grid[y][x] & 2 == 0:
                neighbors.append((x + 1, y))
            if grid[y][x] & 4 == 0:
                neighbors.append((x, y + 1))
            if grid[y][x] & 8 == 0:
                neighbors.append((x - 1, y))
            graph[(x, y)] = neighbors
    return graph


def pathfinding(grid, start, end):
    graph = create_graph(grid)
    queue = deque([start])
    parents = {start:None}

    while queue:
        node = queue.popleft()
        if node == end:
            path = []
            while node is not None:
                path.append(node)
                node = parents[node]
            return path[::-1]

        for neighbor in graph.get(node, []):
            if neighbor not in parents:
                parents[neighbor] = node
                queue.append(neighbor)
    return None
