from .mazegenerator import MazeGenerator

def print_maze(maze_obj: MazeGenerator) -> None:
    maze = maze_obj.maze
    height = len(maze)
    width = len(maze[0])

    grid = [['██'] * (width * 2 + 1) for _ in range(height * 2 + 1)]
    
    for y in range(height):
        for x in range(width):
            cell = maze[y][x]
            
            gy = y * 2 + 1
            gx = x * 2 + 1
            
            if cell != 15:
                grid[gy][gx] = '  '
                
            if not (cell & 1):  # North
                grid[gy - 1][gx] = '  '
            if not (cell & 2):  # East
                grid[gy][gx + 1] = '  '
            if not (cell & 4):  # South
                grid[gy + 1][gx] = '  '
            if not (cell & 8):  # West
                grid[gy][gx - 1] = '  '
                
    sx, sy = maze_obj.maze_entry
    ex, ey = maze_obj.maze_exit
    grid[sy * 2 + 1][sx * 2 + 1] = '🟢'  # Or use 'SS' 
    grid[ey * 2 + 1][ex * 2 + 1] = '🏁'  # Or use 'EE'

    for row in grid:
        print("".join(row))

# ==========================================
# Example Usage:
# ==========================================
if __name__ == "__main__":
    # Generate a 15x15 maze
    generator = MazeGenerator(size=(15, 15), perfect=True)
    
    print(f"Shortest path: {generator.shortest_path}\n")
    print_maze(generator)