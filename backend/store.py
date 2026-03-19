
import json
from pathlib import Path

import numpy as np

DATA = Path("/app/data")
DATA.mkdir(parents=True, exist_ok=True)


def _path(repo: str) -> Path:
    return DATA / f"{repo.replace('/', '__')}.json"


def load(repo: str) -> dict[str, np.ndarray]:
    p = _path(repo)
    if not p.exists():
        return {}
    return {k: np.array(v) for k, v in json.loads(p.read_text()).items()}


def save(repo: str, cache: dict[str, np.ndarray]):
    _path(repo).write_text(json.dumps({k: v.tolist() for k, v in cache.items()}))


def clear(repo: str):
    p = _path(repo)
    if p.exists():
        p.unlink()


def count(repo: str) -> int:
    return len(load(repo))
