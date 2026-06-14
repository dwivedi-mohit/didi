import sys
from pathlib import Path

from loguru import logger

from src.config.constants import LOGS_DIR


class PipelineLogger:
    _initialized = False

    @classmethod
    def setup(cls, log_level: str = "INFO", log_rotation: str = "10 MB", log_retention: int = 3) -> None:
        if cls._initialized:
            return

        LOGS_DIR.mkdir(parents=True, exist_ok=True)

        logger.remove()

        logger.add(
            sys.stdout,
            level=log_level,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level:8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        )

        logger.add(
            LOGS_DIR / "pipeline_{time}.log",
            rotation=log_rotation,
            retention=log_retention,
            level="DEBUG",
            format="{time} | {level:8} | {name}:{function}:{line} | {message}",
            serialize=True,
        )

        logger.add(
            LOGS_DIR / "errors_{time}.log",
            rotation="50 MB",
            retention=7,
            level="ERROR",
            format="{time} | {level:8} | {name}:{function}:{line} | {message}",
        )

        cls._initialized = True
        logger.info(f"Logging initialized at {log_level} level")
