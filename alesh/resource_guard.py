"""
alesh/resource_guard.py
Ini realisasi teknis dari "melindungi pengguna dari AI/AGI lain sampai limit
tertentu". Yang bisa dilakukan secara nyata bukan "mendeteksi AGI", tapi:
membatasi konsumsi resource (CPU/RAM) proses tertentu berdasarkan kondisi
perangkat (baterai, suhu, sisa storage), supaya aplikasi AI berat (mis. model
lokal yang jalan terus) tidak membuat perangkat overheat / boros baterai /
disk penuh.
"""
import psutil
from common.logger import get_logger

logger = get_logger("ALESH.resource_guard")


def get_device_condition() -> dict:
    condition = {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage("/").percent,
        "battery_percent": None,
        "on_battery": None,
    }
    battery = psutil.sensors_battery()
    if battery is not None:
        condition["battery_percent"] = battery.percent
        condition["on_battery"] = not battery.power_plugged
    return condition


def decide_limit(condition: dict) -> dict:
    """
    Aturan sederhana yang bisa disesuaikan pengguna:
    - Baterai < 20% dan tidak dicas -> batasi proses berat jadi prioritas rendah.
    - RAM > 90% terpakai -> minta proses AI berat dijeda/dibatasi.
    - Disk > 95% -> hentikan proses yang menulis file besar (mis. cache model AI).
    """
    actions = []
    if condition["battery_percent"] is not None and condition["battery_percent"] < 20 and condition["on_battery"]:
        actions.append("lower_priority")
    if condition["memory_percent"] > 90:
        actions.append("suggest_pause")
    if condition["disk_percent"] > 95:
        actions.append("block_disk_write")
    return {"condition": condition, "actions": actions}


def apply_limit_to_process(pid: int, lower_priority: bool = False):
    """Terapkan batasan nyata ke satu proses (misal proses yang menjalankan model AI lain)."""
    try:
        proc = psutil.Process(pid)
        if lower_priority:
            # nilai "nice" lebih tinggi = prioritas lebih rendah (Unix-style; psutil handle cross-platform)
            proc.nice(10)
            logger.info(f"Menurunkan prioritas proses PID {pid} ({proc.name()}) karena kondisi perangkat kritis")
        return True
    except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
        logger.warning(f"Tidak bisa membatasi PID {pid}: {e}")
        return False


def guard_once(target_pids: list[int] | None = None) -> dict:
    """Satu siklus pengecekan kondisi perangkat + terapkan aksi kalau perlu."""
    condition = get_device_condition()
    plan = decide_limit(condition)

    if target_pids and "lower_priority" in plan["actions"]:
        for pid in target_pids:
            apply_limit_to_process(pid, lower_priority=True)

    if plan["actions"]:
        logger.warning(f"Kondisi perangkat kritis: {plan}")
    return plan
