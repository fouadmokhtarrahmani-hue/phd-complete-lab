"""utils/logger.py — Système de logging centralisé."""
import logging
from datetime import datetime

def get_logger(name: str, level=logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter('%(asctime)s [%(name)s] %(levelname)s: %(message)s',
                                          datefmt='%H:%M:%S'))
        logger.addHandler(h)
    return logger

LAB_LOGGER = get_logger("PhDLab")
