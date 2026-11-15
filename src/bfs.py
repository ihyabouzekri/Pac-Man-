from collections import deque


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


def pathfinding(grid, start, end, num_paths=3):
    graph = create_graph(grid)
    queue = deque([start])
    parents = {start: None}
    paths = set()

    while queue and len(paths) < num_paths:
        node = queue.popleft()
        if node == end:
            path = []
            while node is not None:
                path.append(node)
                node = parents[node]
            paths.add(tuple(path[::-1][1:7]))

        for neighbor in graph.get(node, []):
            if neighbor not in parents:
                parents[neighbor] = node
                queue.append(neighbor)
    if not paths:
        return []
    paths = list(paths)[0]
    path = list(paths)
    return path
    