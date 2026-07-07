"""
alessio/search.py
Pencarian sederhana atas metadata arsip (nama file, tanggal, dsb).

Ini pencarian berbasis metadata (cepat, tanpa dependensi berat).
Kalau ke depannya mau "AI membantu mencari informasi" dalam arti pencarian
SEMANTIK (misal cari berdasarkan isi/konteks dokumen, bukan cuma nama file),
langkah lanjutnya: index isi file pakai embedding model + vector database
(mis. chromadb/faiss) -- itu peningkatan terpisah dari fondasi metadata ini.
"""
import json
import os
from datetime import datetime
from alessio.archiver import INDEX_PATH


def _load_index() -> list[dict]:
    if not os.path.exists(INDEX_PATH):
        return []
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def search_by_name(keyword: str) -> list[dict]:
    keyword = keyword.lower()
    return [
        entry for entry in _load_index()
        if keyword in os.path.basename(entry["original_path"]).lower()
    ]


def search_by_date_range(start: str, end: str) -> list[dict]:
    """start, end format: 'YYYY-MM-DD'"""
    start_dt = datetime.fromisoformat(start)
    end_dt = datetime.fromisoformat(end)
    results = []
    for entry in _load_index():
        archived_at = datetime.fromisoformat(entry["archived_at"])
        if start_dt <= archived_at <= end_dt:
            results.append(entry)
    return results


def get_all() -> list[dict]:
    return _load_index()
