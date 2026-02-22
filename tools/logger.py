"""
Centralised logging configuration.
Call setup_logging() once at application startup.
"""

import logging
import os
import sys


def setup_logging() -> None:
    """
    Configure root logger.

    Log level is read from the LOG_LEVEL environment variable (default: INFO).
    Output goes to stdout so container runtimes can capture it.
    """
    level_name = os.environ.get("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    logging.basicConfig(
        level=level,
        stream=sys.stdout,
        format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    # Reduce noise from third-party libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.WARNING)
    logging.getLogger("aiohttp").setLevel(logging.WARNING)
