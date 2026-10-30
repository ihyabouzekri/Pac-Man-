from typing import Dict
from rich import print
from .mazegenerator.mazegenerator import MazeGenerator
import commentjson

def get_config(config: str):
    with open(config, "r") as f:
        content =  commentjson.load(f)
    return content
    res = ""
    for line in content.split('\n'):
        line = line.split('#', 1)[0]
        if not line:
            continue
        else:
            res+=line
    return json.loads(json.dumps(res))

def get_maze(config: Dict):
    size = (config.get("width", 15), config.get("height", 15))
    entry = ()
    exit = ()
    seed = (config.get("seed", 42))
    generator = MazeGenerator()

def main():
    config: Dict = get_config("src/config.json")
    print(config)
    # maze = get_maze(config)

if __name__ == "__main__":
    main()
