"""
alesh/behavior_monitor.py
Deteksi berbasis PERILAKU, bukan signature. Ini yang menutupi kelemahan
malware_scanner.py untuk ancaman baru/belum dikenal.

Heuristik yang dipakai (sengaja sederhana & bisa dijelaskan, bukan black-box):
1. Ransomware-like: banyak file di satu folder berubah/ter-enkripsi dalam
   waktu singkat -> dicurigai proses enkripsi massal.
2. Spyware-like: proses yang mengakses mikrofon/kamera/clipboard terus-menerus
   tanpa jendela aplikasi aktif (butuh psutil + OS-specific API, di sini
   kerangka dasarnya saja karena akses mic/cam butuh library native per-OS).

Ini FRAMEWORK, bukan produk jadi -- ambang batas (threshold) harus dikalibrasi
dengan data nyata supaya tidak banyak false positive.
"""
import time
from collections import defaultdict, deque
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer
from common.logger import get_logger

logger = get_logger("ALESH.behavior")


class RansomwareLikeHandler(FileSystemEventHandler):
    """
    Menghitung event modifikasi file per folder dalam jendela waktu tertentu.
    Kalau melebihi threshold -> flag sebagai indikasi ransomware.
    """

    def __init__(self, window_seconds: int = 10, threshold: int = 30, on_alert=None):
        super().__init__()
        self.window_seconds = window_seconds
        self.threshold = threshold
        self.on_alert = on_alert or (lambda path, count: None)
        self._events: deque[float] = deque()

    def _register_event(self, path: str):
        now = time.time()
        self._events.append(now)
        # buang event yang sudah di luar jendela waktu
        while self._events and now - self._events[0] > self.window_seconds:
            self._events.popleft()

        if len(self._events) >= self.threshold:
            logger.error(
                f"POLA MENCURIGAKAN (mirip ransomware): {len(self._events)} "
                f"perubahan file dalam {self.window_seconds}s di sekitar {path}"
            )
            self.on_alert(path, len(self._events))
            self._events.clear()

    def on_modified(self, event):
        if not event.is_directory:
            self._register_event(event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            self._register_event(event.src_path)


def watch_for_ransomware_pattern(paths_to_watch: list[str], on_alert=None, window_seconds=10, threshold=30):
    """
    Jalankan observer watchdog untuk beberapa folder sekaligus.
    Return objek Observer supaya caller bisa .stop() kapan saja.
    """
    observer = Observer()
    handler = RansomwareLikeHandler(window_seconds, threshold, on_alert)
    for path in paths_to_watch:
        observer.schedule(handler, path, recursive=True)
        logger.info(f"Memantau folder untuk pola ransomware: {path}")
    observer.start()
    return observer
