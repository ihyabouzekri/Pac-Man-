import random, pygame, time, sys, math
from mazegenerator.mazegenerator import MazeGenerator
from .player import Player
from src.ghosts import *


# wall bit flags
N, E, S, W = 1, 2, 4, 8


class Maze:

    def __init__(self, config: dict, width: int = 15, height: int = 15):
        self.grid = self.prepare_maze(config, width, height)

    def prepare_maze(self, config: dict, width: int, height: int
                     ) -> list[list[int]]:
        maze_obj = MazeGenerator(
                    size=(width, height), seed=config.get("seed", 42), perfect=False)

        return maze_obj.maze

    def load_images(self):
        self._load_wall_images()
        self._load_gums_images()
        self._load_maze_assets()
    
    def _load_maze_assets(self):
        # levels
        self.level_image = {
            "1": pygame.image.load("graphics/levels/level_1.png"),
            "2": pygame.image.load("graphics/levels/level_2.png"),
            "3": pygame.image.load("graphics/levels/level_3.png"),
            "4": pygame.image.load("graphics/levels/level_4.png"),
            "5": pygame.image.load("graphics/levels/level_5.png"),
            "6": pygame.image.load("graphics/levels/level_6.png"),
            "7": pygame.image.load("graphics/levels/level_7.png"),
            "8": pygame.image.load("graphics/levels/level_8.png"),
            "9": pygame.image.load("graphics/levels/level_9.png"),
            "10": pygame.image.load("graphics/levels/level_10.png")
        }

        # other assets
        self.info_bar_image = pygame.image.load("graphics/other_assets/info_bar.png")
        self.pause_icon = pygame.image.load("graphics/other_assets/pause_icon.png")
        self.heart_image = pygame.image.load("graphics/other_assets/heart.png")
        self.level_mode_image = {
            "normal": pygame.image.load("graphics/other_assets/mode_normal.png"),
            "cheat": pygame.image.load("graphics/other_assets/mode_cheat.png")
        }
        self.alphanum = {
            "0": pygame.image.load("graphics/alphanumerique/0.png"),
            "1": pygame.image.load("graphics/alphanumerique/1.png"),
            "2": pygame.image.load("graphics/alphanumerique/2.png"),
            "3": pygame.image.load("graphics/alphanumerique/3.png"),
            "4": pygame.image.load("graphics/alphanumerique/4.png"),
            "5": pygame.image.load("graphics/alphanumerique/5.png"),
            "6": pygame.image.load("graphics/alphanumerique/6.png"),
            "7": pygame.image.load("graphics/alphanumerique/7.png"),
            "8": pygame.image.load("graphics/alphanumerique/8.png"),
            "9": pygame.image.load("graphics/alphanumerique/9.png"),
            "q": pygame.image.load("graphics/alphanumerique/Q.png"),
            "w": pygame.image.load("graphics/alphanumerique/W.png"),
            "e": pygame.image.load("graphics/alphanumerique/E.png"),
            "r": pygame.image.load("graphics/alphanumerique/R.png"),
            "t": pygame.image.load("graphics/alphanumerique/T.png"),
            "y": pygame.image.load("graphics/alphanumerique/Y.png"),
            "u": pygame.image.load("graphics/alphanumerique/U.png"),
            "i": pygame.image.load("graphics/alphanumerique/I.png"),
            "o": pygame.image.load("graphics/alphanumerique/O.png"),
            "p": pygame.image.load("graphics/alphanumerique/P.png"),
            "a": pygame.image.load("graphics/alphanumerique/A.png"),
            "s": pygame.image.load("graphics/alphanumerique/S.png"),
            "d": pygame.image.load("graphics/alphanumerique/D.png"),
            "f": pygame.image.load("graphics/alphanumerique/F.png"),
            "g": pygame.image.load("graphics/alphanumerique/G.png"),
            "h": pygame.image.load("graphics/alphanumerique/H.png"),
            "j": pygame.image.load("graphics/alphanumerique/J.png"),
            "k": pygame.image.load("graphics/alphanumerique/K.png"),
            "l": pygame.image.load("graphics/alphanumerique/L.png"),
            "z": pygame.image.load("graphics/alphanumerique/Z.png"),
            "x": pygame.image.load("graphics/alphanumerique/X.png"),
            "c": pygame.image.load("graphics/alphanumerique/C.png"),
            "v": pygame.image.load("graphics/alphanumerique/V.png"),
            "b": pygame.image.load("graphics/alphanumerique/B.png"),
            "n": pygame.image.load("graphics/alphanumerique/N.png"),
            "m": pygame.image.load("graphics/alphanumerique/M.png")
        }
    
    def _load_wall_images(self):
        self.horizontal = pygame.image.load(
            "graphics/walls/horizontal.png").convert_alpha()
        self.vertical = pygame.image.load(
            "graphics/walls/vertical.png").convert_alpha()
        self.full = pygame.image.load(
            "graphics/walls/full.png").convert_alpha()
    
    def _load_gums_images(self):
        self.gum = pygame.image.load("graphics/gums/pacgum.png")
        self.super_gum = pygame.image.load("graphics/gums/super_pacgum.png")
    
    def draw_gums(self, screen, gums, super_gums, cell_size: int):
        for coord in gums:
            if gums[coord]:
                x, y = coord
                screen.blit(self.gum, (x * cell_size + 238, y * cell_size + 261))
        
        for gum in super_gums:
            x, y = gum
            screen.blit(self.super_gum, (x * cell_size + 238, y * cell_size + 261))

    def _draw_hearts(self, screen, lives: int):
        heart_off_set = 0
        for i in range(lives):
            screen.blit(self.heart_image, (292 + heart_off_set, 1566))
            heart_off_set += 57.5  # 57.5 lenght of heart icon
    
    def _draw_numbers(self, screen, number: int, pos: tuple[float, float]):
        score_str = str(number)
        x, y = pos

        print(number)
        number_off_set = 0  # 20.5 and 41 in case of other numbers
        for num in score_str:
            screen.blit(self.alphanum[num], (x + number_off_set, y))
            number_off_set = number_off_set + 44 if num != "1" else number_off_set + 30.5
    
    def _draw_remaining_time(self, screen, time):
        pass

    def _draw_level_assets(self, screen, level):
        # level Image + info bar + level mode
        screen.blit(self.pause_icon, (-20, -40))
        screen.blit(self.level_image[level["level"]], (543, 42))
        screen.blit(self.info_bar_image, (241, 1481))
        screen.blit(self.level_mode_image[level["mode"]], (1137.5, 1576))
        
        self._draw_hearts(screen, level["lives"])

        # score
        self._draw_numbers(screen, level["score"], (897, 1566))
        self._draw_numbers(screen, int(level["time"]), (616, 1566))

        # time
        self._draw_remaining_time(screen, level["time"])

    def _draw_maze_walls(self, screen, cell_size):

        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                px, py = x * cell_size + 238, y * cell_size + 261

                # straight walls
                if (cell & N) and (cell & W) and (cell & E) and (cell & S):
                    screen.blit(self.full, (px, py))
                    continue
                if (cell & N) and y != 0 and self.grid[y - 1][x] != 15:
                    screen.blit(self.horizontal, (px, py))
                if (cell & W) and x != 0 and self.grid[y][x - 1] != 15:
                    screen.blit(self.vertical, (px, py))
                
                # this draws borders
                if x == len(row) - 1:
                    screen.blit(self.vertical, (px + cell_size, py))
                if y == len(self.grid) - 1:
                    screen.blit(self.horizontal, (px, py + cell_size))
                if y == 0:
                    screen.blit(self.horizontal, (px, py))
                if x == 0:
                    screen.blit(self.vertical, (px, py))

        # corners, drawn last so they cover the ends of the walls
        screen.blit(self.full, (len(self.grid[0]) * cell_size + 247, 196))
        screen.blit(self.full, (173, 196))
        screen.blit(self.full, (173, len(self.grid) * cell_size + 272))
        screen.blit(self.full, (
            len(self.grid[0]) * cell_size + 247,
            len(self.grid) * cell_size + 270))

    def draw_maze(self, screen, cell_size: int, level: dict):

        self._draw_level_assets(screen, level)
        self._draw_maze_walls(screen, cell_size)


class Level:

    level_number = 1
    speed = 1.25

    def __init__(self, config: dict):

        # config
        self.config = config

        # speeds
        self.player_speed = 4 * config["cell_size"]
        self.ghosts_speed = {
                "red": 1 * Level.speed * config["cell_size"],
                "orange": 1 * Level.speed * config["cell_size"],
                "blue": 1 * Level.speed * config["cell_size"],
                "pink": 1 * Level.speed * config["cell_size"]
                }

        # maze + grid
        self.maze = Maze(config, config["width"], config["height"])
        self.grid = self.maze.grid
        
        # gums
        self.super_pacgums, self.pacgums = self.set_pacgums(self.grid)
        self.total_gums = self._count_gums()
        self.eaten_gums = 0

        # player
        self.player = Player(self.grid, self.player_speed, config["cell_size"], respawn=(config["width"] // 2, config["height"] // 2))
        self.play_mode = "normal"

        # ghosts
        self.ghosts = self._create_ghosts(self.ghosts_speed, config["cell_size"])
        self.ghosts_mode = "chase"

        # level_timer
        self.level_time = 110
        self.start_time = time.perf_counter()
        self.passed_time = 0

    def _count_gums(self):
        total = 0
        for coord in self.pacgums:
            if self.pacgums[coord]:
                total += 1

        return total
    
    def check_gums(self):
        gums = self.pacgums
        player = (int(self.player.cell.x), int(self.player.cell.y))

        if gums[player]:
            gums[player] = False
            self.eaten_gums += 1
            Player.score += 5

    def check_supergums(self):
        player = (int(self.player.cell.x), int(self.player.cell.y))
        super_gums = self.super_pacgums

        for index, gum in enumerate(super_gums):
            if player == gum:
                super_gums.pop(index)
                Player.score += 20

                # update ghost state and path (superpac gum was eaten by the player)
                self.change_ghosts_state("frightened")

    def _create_ghosts(self, ghosts_speed: dict[str, float], cell_size):
        return [
            RedGhost(self.grid, ghosts_speed["red"], cell_size),
            OrangeGhost(self.grid, ghosts_speed["orange"], cell_size),
            PinkGhost(self.grid, ghosts_speed["pink"], cell_size),
            BlueGhost(self.grid, ghosts_speed["blue"], cell_size)
        ]
    
    def change_ghosts_state(self, mode):
        self.ghosts_mode = mode
        
        for ghost in self.ghosts:
            if ghost.mode != "eaten":
                ghost.mode = mode
                ghost.update_path(self.player.cell, self.player.move_direction)
            # start a counter
            self.start_time = time.perf_counter()
    
    def check_level_state(self):
        if self.total_gums == self.eaten_gums:
            print("you finished this level")
            sys.exit()
        
        now = time.perf_counter()
        self.passed_time = now - self.start_time

        if self.level_time - self.passed_time <= 0:
            raise ValueError("GAME OVER")
        
    def check_ghosts_timer(self):
        if self.ghosts_mode == "frightened":
            current = time.perf_counter()

            if current - self.start_time >= 8:
                self.change_ghosts_state("chase")
    
    def check_player_timer(self):
        now = time.perf_counter()

        if now - self.player.respawn_timer >= 5:
            self.player.touchable = True

    def check_ghosts_colision(self):
        # player positions: p_x1, p_x2, p_y1, p_y2
        x, y = self.player.player_pos()

        p_x = x + 0.5
        p_y = y + 0.5

        for ghost in self.ghosts:
            x, y = ghost.ghost_pos()

            g_x = x + 0.5
            g_y = y + 0.5

            if math.dist((p_x, p_y), (g_x, g_y)) <= 0.5:
                
                if ghost.mode == "chase":
                    self.player.lose_life()
                    self.player.touchable = False
                    self.player.respawn_timer = time.perf_counter()
                    return
                elif ghost.mode == "frightened":
                    ghost.mode = "eaten"
                    ghost.update_path(self.player.cell, self.player.move_direction)
                    Player.score += 100
                    return

        # loop on ghosts
        # ghost positions: g_x1, g_x2, g_y1, g_y2
        # check against player postions (if (p_x1 < g_x1 < px2 or p_x1 < g_x2 < px2) and (p_y1 < g_y1 < py2 or p_y1 < g_y2 < py2))
            # ghost_mode = "chase": lose life + respawn player (after 2 seconds)
            # ghost_mode = "friethned": change ghost_mode = "eaten" + its path + respawn (after 2 seconds)

    @staticmethod
    def set_pacgums(grid: list[list[int]]) -> tuple[list[tuple], dict[tuple, bool]]:
        percentage = 50 / 100.0
        super_pacgums = [(0, 0), (0, len(grid) - 1), (len(grid[0]) - 1, 0), (len(grid[0]) - 1, len(grid) - 1)]
        pacgums = {}

        for y in range(len(grid)):
            for x in range(len(grid[0])):
                if grid[y][x] == 15:
                    pacgums[(x, y)] = False
                    continue
                if (x, y) not in super_pacgums and random.random() < percentage :  # we can add a %80 of set pacgums or not
                    pacgums[(x, y)] = True
                else :
                    pacgums[(x, y)] = False

        return super_pacgums, pacgums
