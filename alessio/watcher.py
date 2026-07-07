"""
alessio/watcher.py
Memantau folder sumber dan mencatat file baru/berubah ke dalam antrean.
Antrean ini nanti dipakai archiver.py saat siklus 6 jam berjalan, supaya
archiver tidak perlu scan ulang seluruh folder tiap kali (lebih efisien
untuk folder besar).
"""
import threading
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer
from common.logger import get_logger

logger = get_logger("ALESSIO.watcher")


class PendingFilesTracker(FileSystemEventHandler):
    def __init__(self):
        super().__init__()
        self._lock = threading.Lock()
        self._pending: set[str] = set()

    def _add(self, path: str):
        with self._lock:
            self._pending.add(path)

    def on_created(self, event):
        if not event.is_directory:
            self._add(event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self._add(event.src_path)

    def pop_all(self) -> list[str]:
        """Ambil semua file pending lalu kosongkan antrean (dipanggil archiver tiap siklus)."""
        with self._lock:
            files = list(self._pending)
            self._pending.clear()
        return files


def start_watching(paths: list[str]) -> tuple[Observer, PendingFilesTracker]:
    tracker = PendingFilesTracker()
    observer = Observer()
    for path in paths:
        observer.schedule(tracker, path, recursive=True)
        logger.info(f"ALESSIO memantau folder: {path}")
    observer.start()
    return observer, tracker
