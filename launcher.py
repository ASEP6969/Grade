"""
launcher.py
Titik masuk TUNGGAL untuk menjalankan ALESH dan ALESSIO bersamaan, otonom,
tanpa perlu buka dua terminal atau ketik command lagi setelah setup awal.

Cara pakai:
    1. Isi config.yaml (folder mana yang mau dipantau/diarsipkan)
    2. python launcher.py
    3. (Opsional) Daftarkan sebagai service OS supaya nyala otomatis saat
       komputer boot -- lihat folder os_service/ untuk contoh systemd,
       launchd, dan Windows Task Scheduler.

Setelah dijalankan, launcher ini:
- Menjalankan ALESH dan ALESSIO sebagai thread terpisah dalam satu proses.
- Memantau kesehatan tiap thread tiap beberapa detik.
- Kalau salah satu mati tak terduga (crash), otomatis di-restart tanpa
  perlu intervensi manual.
- Berjalan terus sampai dihentikan manual (Ctrl+C) atau proses OS-nya
  dimatikan (mis. lewat systemctl stop).
"""
import os
import sys
import time
import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common.logger import get_logger
from common.config import load_config
from alesh.main import Alesh
from alessio.main import Alessio

logger = get_logger("launcher")

_shutdown = False


def _handle_signal(signum, frame):
    global _shutdown
    logger.info(f"Menerima sinyal berhenti ({signum}). Mematikan plugin dengan aman...")
    _shutdown = True


signal.signal(signal.SIGINT, _handle_signal)
signal.signal(signal.SIGTERM, _handle_signal)


def build_plugins(cfg: dict):
    alesh_cfg = cfg["alesh"]
    alessio_cfg = cfg["alessio"]

    alesh = Alesh(
        watch_paths=alesh_cfg["watch"],
        resource_check_interval=alesh_cfg.get("resource_check_interval_seconds", 15),
    )
    alessio = Alessio(
        watch_paths=alessio_cfg["watch"],
        interval_hours=alessio_cfg.get("interval_hours", 6),
    )
    return {"ALESH": alesh, "ALESSIO": alessio}


def main():
    cfg = load_config()
    backoff = cfg.get("autorestart_backoff_seconds", 10)
    plugins = build_plugins(cfg)

    for plugin in plugins.values():
        plugin.start()
        logger.info(f"{plugin.name} dimulai.")

    logger.info("Launcher aktif. Kedua plugin berjalan otonom di background.")

    health_check_interval = 10
    while not _shutdown:
        time.sleep(health_check_interval)
        for key, plugin in list(plugins.items()):
            if not plugin.is_running():
                logger.warning(f"{key} berhenti tak terduga. Restart dalam {backoff} detik...")
                time.sleep(backoff)
                # bangun ulang instance baru dari config supaya state bersih
                fresh_cfg = load_config()
                new_plugins = build_plugins(fresh_cfg)
                plugins[key] = new_plugins[key]
                plugins[key].start()
                logger.info(f"{key} berhasil di-restart.")

    for plugin in plugins.values():
        plugin.stop()
        logger.info(f"{plugin.name} dihentikan.")
    logger.info("Launcher selesai.")


if __name__ == "__main__":
    main()
