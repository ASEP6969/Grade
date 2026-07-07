"""
common/logger.py
Logger terpusat dipakai oleh ALESH dan ALESSIO agar format log konsisten
dan mudah dipantau dari satu tempat (misal dashboard nanti).
"""
import logging
import os

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOG_DIR, exist_ok=True)


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # sudah pernah dibuat, jangan dobel handler

    logger.setLevel(logging.INFO)
    logger.propagate = False  # cegah duplikat: jangan teruskan ke root logger
    fmt = logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ke console
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    logger.addHandler(console)

    # ke file (per plugin)
    file_handler = logging.FileHandler(os.path.join(LOG_DIR, f"{name}.log"), encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    return logger
