import os
from pathlib import Path


CACHE_DIR = Path(__file__).parent.parent / ".data_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def read(file_name: str) -> str | None:
    if os.path.isfile(CACHE_DIR / file_name):
        with open(CACHE_DIR / file_name) as f:
            return f.read()

    return None


def write(file_name: str, contents: str) -> None:
    with open(CACHE_DIR / file_name, "w") as f:
        f.write(contents)
