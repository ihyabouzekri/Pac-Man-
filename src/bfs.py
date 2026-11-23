from collections import deque

Grid = list[list[int]]
Cell = tuple[int, int]


def create_graph(grid: Grid) -> dict[Cell, list[Cell]]:
    h = len(grid)
    w = len(grid[0])
    graph: dict[Cell, list[Cell]] = {}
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


def pathfinding(grid: Grid, start: Cell, end: Cell,
                ) -> list[Cell]:
    graph = create_graph(grid)
    queue: deque[Cell] = deque([start])
    parents: dict[Cell, Cell | None] = {start: None}

    while queue:
        node = queue.popleft()
        if node == end:
            path: list[Cell] = []
            current: Cell | None = node
            while current is not None:
                path.append(current)
                current = parents[current]
            return path[::-1][1:]

        for neighbor in graph.get(node, []):
            if neighbor not in parents:
                parents[neighbor] = node
                queue.append(neighbor)

    return []
