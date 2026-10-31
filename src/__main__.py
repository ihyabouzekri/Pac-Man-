from typing import Dict
from rich import print
from .mazegenerator.mazegenerator import MazeGenerator
import commentjson
from .validation import ConfigValidator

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
    return MazeGenerator(size=size, seed=seed)

def main():
    config: Dict = get_config("src/config.json")
    print(config)
    maze = get_maze(config)

if __name__ == "__main__":

    main()

