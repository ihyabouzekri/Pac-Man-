"""Maze pathfinding on a grid of wall-encoded cells using BFS."""
from collections import deque

# A grid of cells; each cell is a bitmask of walls (see `create_graph`).
Grid = list[list[int]]
# A cell coordinate as (x, y).
Cell = tuple[int, int]


class Bfs:
    @staticmethod
    def create_graph(grid: Grid) -> dict[Cell, list[Cell]]:
        """Build an adjacency list from a grid of wall bitmasks.

        Each cell value encodes which walls are present using bit flags:

        * ``1``: wall on the top (north) side
        * ``2``: wall on the right (east) side
        * ``4``: wall on the bottom (south) side
        * ``8``: wall on the left (west) side

        Args:
            grid: A rectangular 2D list indexed as ``grid[y][x]``, where each
                value is a bitmask of the walls surrounding that cell.

        Returns:
            A dictionary mapping each ``(x, y)`` cell to the list of
            reachable adjacent cells, in the order north, east, south, west.
        """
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

    @staticmethod
    def pathfinding(grid: Grid, start: Cell, end: Cell,
                    ) -> list[Cell]:
        """Find a shortest path between two cells using breadth-first search.

        Args:
            grid: A rectangular 2D list indexed as ``grid[y][x]``, where each
                value is a bitmask of walls (see `create_graph`).
            start: The ``(x, y)`` coordinates of the starting cell.
            end: The ``(x, y)`` coordinates of the destination cell.

        Returns:
            The ordered list of cells to traverse from ``start`` to ``end``,
            excluding ``start`` itself and including ``end``. Returns an
            empty list if no path exists. If ``start == end``, the result is
            also an empty list.
        """
        graph = Bfs.create_graph(grid)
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
