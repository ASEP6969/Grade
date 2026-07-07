"""
common/config.py
Load config.yaml sekali di startup. Kalau file/folder yang ditulis di
config tidak ada, cuma di-warning (bukan crash) supaya service tetap
bisa jalan untuk folder lain yang valid.
"""
import os
import yaml
from common.logger import get_logger

logger = get_logger("config")

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config.yaml")


def load_config(path: str = CONFIG_PATH) -> dict:
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"config.yaml tidak ditemukan di {path}. "
            f"Salin dari contoh dan sesuaikan folder yang ingin dipantau."
        )
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    for section in ("alesh", "alessio"):
        for path_str in cfg.get(section, {}).get("watch", []):
            if not os.path.exists(path_str):
                logger.warning(f"[{section}] Folder belum ada / tidak ditemukan: {path_str}")

    return cfg
