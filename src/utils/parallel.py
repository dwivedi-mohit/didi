import concurrent.futures
from typing import Callable, Dict, List, TypeVar

from loguru import logger

T = TypeVar("T")
R = TypeVar("R")


class ParallelProcessor:
    def __init__(self, max_workers: int = 4) -> None:
        self.max_workers = max_workers

    def run(self, tasks: Dict[str, Callable[[], T]]) -> Dict[str, T]:
        results = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_map = {executor.submit(fn): name for name, fn in tasks.items()}
            for future in concurrent.futures.as_completed(future_map):
                name = future_map[future]
                try:
                    results[name] = future.result()
                    logger.debug(f"Parallel task '{name}' completed")
                except Exception as e:
                    logger.error(f"Parallel task '{name}' failed: {e}")
                    raise
        return results
