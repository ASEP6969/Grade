"""
alessio/archiver.py
Mengarsipkan file (kompres jadi zip) tiap siklus, menyimpannya ke
"pusat data" (di sini disimulasikan sebagai folder lokal `archive_store/`,
tapi fungsi `upload_to_datacenter` adalah titik yang bisa diganti dengan
API cloud storage sungguhan: S3, Google Drive API, dsb).

Metadata tiap file (nama asli, path, ukuran, hash, waktu arsip) dicatat
di index.json supaya bisa dicari nanti (lihat search.py).
"""
import hashlib
import json
import os
import zipfile
from datetime import datetime
from common.logger import get_logger

logger = get_logger("ALESSIO.archiver")

ARCHIVE_STORE = os.path.join(os.path.dirname(__file__), "archive_store")
INDEX_PATH = os.path.join(ARCHIVE_STORE, "index.json")
os.makedirs(ARCHIVE_STORE, exist_ok=True)


def _load_index() -> list[dict]:
    if not os.path.exists(INDEX_PATH):
        return []
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_index(index: list[dict]):
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)


def _hash_file(path: str) -> str | None:
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def upload_to_datacenter(zip_path: str) -> str:
    """
    Placeholder untuk upload ke storage eksternal sungguhan.
    Ganti isi fungsi ini dengan, misal:
        boto3 untuk S3, atau Google Drive API, dsb.
    Untuk sekarang: arsip disimpan di ARCHIVE_STORE (lokal) sebagai simulasi pusat data.
    """
    logger.info(f"(simulasi) Arsip disimpan sebagai 'pusat data' lokal di: {zip_path}")
    return zip_path


def archive_files(file_paths: list[str]) -> str | None:
    """Kompres daftar file jadi satu zip, catat ke index, lalu 'upload'."""
    file_paths = [p for p in file_paths if os.path.exists(p)]
    if not file_paths:
        logger.info("Tidak ada file baru untuk diarsipkan siklus ini.")
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_name = f"archive_{timestamp}.zip"
    zip_path = os.path.join(ARCHIVE_STORE, zip_name)

    index = _load_index()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in file_paths:
            arcname = os.path.basename(path)
            zf.write(path, arcname=arcname)
            index.append({
                "original_path": path,
                "archived_in": zip_name,
                "size_bytes": os.path.getsize(path),
                "sha256": _hash_file(path),
                "archived_at": datetime.now().isoformat(),
            })

    _save_index(index)
    upload_to_datacenter(zip_path)
    logger.info(f"Berhasil mengarsipkan {len(file_paths)} file ke {zip_name}")
    return zip_path
