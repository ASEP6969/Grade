"""
alesh/main.py
Entry point ALESH sebagai plugin/service.

Cara pakai:
    python -m alesh.main --watch /path/ke/folder/penting

Yang dijalankan:
1. Scan awal (signature-based) pada folder yang dipantau.
2. Pantau perilaku real-time (behavior-based) untuk pola ransomware.
3. Loop resource_guard tiap beberapa detik untuk jaga kondisi perangkat.
"""
import argparse
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.logger import get_logger
from common.plugin_base import PluginBase
from alesh import malware_scanner, behavior_monitor, resource_guard

logger = get_logger("ALESH")


class Alesh(PluginBase):
    name = "ALESH"

    def __init__(self, watch_paths: list[str], resource_check_interval: int = 15):
        super().__init__()
        self.watch_paths = watch_paths
        self.resource_check_interval = resource_check_interval
        self._observer = None

    def _on_ransomware_alert(self, path, count):
        # Titik integrasi: di sini bisa ditambah aksi nyata,
        # misal notifikasi ke pengguna, blokir proses penulis, dll.
        logger.error(f"[AKSI DIPERLUKAN] Aktivitas mencurigakan di {path} ({count} perubahan)")

    def run(self):
        logger.info(f"ALESH mulai. Memantau: {self.watch_paths}")

        # 1) Scan awal
        for path in self.watch_paths:
            if os.path.exists(path):
                results = malware_scanner.scan_directory(path)
                flagged = [r for r in results if r["status"] == "malicious"]
                logger.info(f"Scan awal {path}: {len(results)} file diperiksa, {len(flagged)} dicurigai")

        # 2) Behavior monitor real-time
        existing_paths = [p for p in self.watch_paths if os.path.exists(p)]
        if existing_paths:
            self._observer = behavior_monitor.watch_for_ransomware_pattern(
                existing_paths, on_alert=self._on_ransomware_alert
            )

        # 3) Resource guard loop
        while not self._stop_event.is_set():
            resource_guard.guard_once()
            self._stop_event.wait(self.resource_check_interval)

        if self._observer:
            self._observer.stop()
            self._observer.join()
        logger.info("ALESH berhenti.")


def run_forever(watch_paths, resource_check_interval, backoff_seconds=10):
    """
    Bungkus ALESH dengan auto-restart: kalau run() crash karena error
    tak terduga, log errornya lalu jalan ulang setelah jeda singkat,
    bukan mati total. Ini yang bikin plugin benar-benar otonom.
    """
    while True:
        alesh = Alesh(watch_paths=watch_paths, resource_check_interval=resource_check_interval)
        try:
            alesh.run()
            break  # keluar normal (mis. dihentikan sengaja) -> tidak perlu restart
        except KeyboardInterrupt:
            alesh.stop()
            break
        except Exception as e:
            logger.error(f"ALESH crash tak terduga: {e}. Restart dalam {backoff_seconds} detik...")
            time.sleep(backoff_seconds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ALESH - Artificial General Security plugin")
    parser.add_argument("--watch", nargs="+", help="Folder yang dipantau (opsional, default dari config.yaml)")
    args = parser.parse_args()

    if args.watch:
        watch_paths = args.watch
        interval = 15
    else:
        from common.config import load_config
        cfg = load_config()["alesh"]
        watch_paths = cfg["watch"]
        interval = cfg.get("resource_check_interval_seconds", 15)

    run_forever(watch_paths, interval)

