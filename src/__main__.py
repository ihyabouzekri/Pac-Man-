from typing import Dict
from rich import print
from mazegenerator.mazegenerator import MazeGenerator
import commentjson
from .validation import ConfigValidator
from .amazeing_printer import print_maze
import sys


def get_config(config: str):
    try:
        with open(config, "r") as f:
            content = commentjson.load(f)
        ConfigValidator(**content)
    except Exception:
        raise ValueError("invalid format on config file:", config)
    return content


def get_maze(config: Dict):
    size = (15, 15)
    seed = (config.get("seed", 42))
    return MazeGenerator(size=size, seed=seed).generate()


def main():
    config: Dict = get_config(sys.argv[1])
    print(config)
    get_maze(config)
    print_maze(MazeGenerator((15, 15)))


if __name__ == "__main__":

    main()

