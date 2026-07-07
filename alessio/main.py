"""
alessio/main.py
Entry point ALESSIO sebagai plugin/service.

Cara pakai:
    python -m alessio.main --watch /path/ke/folder --interval-hours 6

Alur:
1. watcher.py memantau folder & mencatat file baru/berubah ke antrean.
2. Tiap N jam (default 6), archiver.py ambil semua file di antrean,
   kompres jadi zip, catat metadata, lalu "upload" ke pusat data.
"""
import argparse
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.logger import get_logger
from common.plugin_base import PluginBase
from alessio import watcher, archiver

logger = get_logger("ALESSIO")


class Alessio(PluginBase):
    name = "ALESSIO"

    def __init__(self, watch_paths: list[str], interval_hours: float = 6):
        super().__init__()
        self.watch_paths = watch_paths
        self.interval_seconds = interval_hours * 3600
        self._observer = None
        self._tracker = None

    def run(self):
        existing_paths = [p for p in self.watch_paths if os.path.exists(p)]
        if not existing_paths:
            logger.error("Tidak ada folder valid untuk dipantau. ALESSIO berhenti.")
            return

        self._observer, self._tracker = watcher.start_watching(existing_paths)
        logger.info(f"ALESSIO aktif. Siklus arsip tiap {self.interval_seconds/3600:.1f} jam.")

        while not self._stop_event.is_set():
            # tunggu sampai interval berikutnya, atau berhenti lebih awal kalau di-stop
            triggered = self._stop_event.wait(self.interval_seconds)
            if triggered:
                break
            pending = self._tracker.pop_all()
            archiver.archive_files(pending)

        self._observer.stop()
        self._observer.join()
        logger.info("ALESSIO berhenti.")


def run_forever(watch_paths, interval_hours, backoff_seconds=10):
    """Auto-restart ALESSIO kalau run() crash tak terduga."""
    while True:
        alessio = Alessio(watch_paths=watch_paths, interval_hours=interval_hours)
        try:
            alessio.run()
            break
        except KeyboardInterrupt:
            alessio.stop()
            break
        except Exception as e:
            logger.error(f"ALESSIO crash tak terduga: {e}. Restart dalam {backoff_seconds} detik...")
            time.sleep(backoff_seconds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ALESSIO - Artificial General Xeroxify plugin")
    parser.add_argument("--watch", nargs="+", help="Folder yang diarsipkan (opsional, default dari config.yaml)")
    parser.add_argument("--interval-hours", type=float, help="Interval arsip (jam)")
    args = parser.parse_args()

    if args.watch:
        watch_paths = args.watch
        interval_hours = args.interval_hours or 6
    else:
        from common.config import load_config
        cfg = load_config()["alessio"]
        watch_paths = cfg["watch"]
        interval_hours = args.interval_hours or cfg.get("interval_hours", 6)

    run_forever(watch_paths, interval_hours)

