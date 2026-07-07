"""
common/plugin_base.py
Kontrak dasar untuk setiap plugin (ALESH, ALESSIO, atau plugin lain nanti)
supaya semuanya punya cara start/stop/status yang seragam. Ini memudahkan
kalau nanti dibuat "launcher" tunggal yang mengelola banyak plugin sekaligus.
"""
from abc import ABC, abstractmethod
import threading
from common.logger import get_logger

_logger = get_logger("plugin_base")


class PluginBase(ABC):
    name: str = "unnamed-plugin"

    def __init__(self):
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self.last_error: Exception | None = None

    @abstractmethod
    def run(self):
        """Loop utama plugin. Harus mengecek self._stop_event secara berkala."""
        raise NotImplementedError

    def _run_wrapped(self):
        try:
            self.run()
        except Exception as e:
            self.last_error = e
            _logger.error(f"{self.name} berhenti karena exception tak tertangani: {e}")

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self.last_error = None
        self._thread = threading.Thread(target=self._run_wrapped, name=self.name, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5)

    def is_running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())
