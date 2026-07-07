# ALESH & ALESSIO — Plugin Desktop

Kerangka awal (starter kit) untuk dua plugin yang berjalan sebagai service di
Windows/Mac/Linux menggunakan Python.

## Struktur

```
ai_plugins/
├── config.yaml           # SATU tempat atur folder yang dipantau/diarsipkan
├── launcher.py           # entry point TUNGGAL: jalankan ALESH+ALESSIO otonom
├── common/               # kode yang dipakai bersama kedua plugin
│   ├── config.py         # loader config.yaml
│   ├── logger.py         # logging terpusat (ke console + file di logs/)
│   └── plugin_base.py    # kontrak start/stop/status seragam + auto-catch crash
├── alesh/                # "Artificial General Security"
│   ├── malware_scanner.py    # deteksi signature-based (hash)
│   ├── behavior_monitor.py   # deteksi behavior-based (pola ransomware)
│   ├── resource_guard.py     # pembatas resource proses AI/berat lain
│   ├── blocklist_hashes.txt  # contoh kosong, isi dengan hash malware nyata
│   └── main.py                # entry point (juga bisa jalan sendiri)
├── alessio/              # "Artificial General Xeroxify"
│   ├── watcher.py         # pantau file baru/berubah
│   ├── archiver.py        # kompres + simpan ke "pusat data" + index
│   ├── search.py          # cari arsip berdasarkan metadata
│   └── main.py             # entry point (juga bisa jalan sendiri)
├── os_service/           # supaya nyala otomatis saat komputer boot
│   ├── alesh-alessio.service       # Linux (systemd)
│   ├── com.user.aleshalessio.plist # macOS (launchd)
│   └── windows_setup.md            # Windows (Task Scheduler / NSSM)
└── requirements.txt
```

## Cara menjalankan otonom (tanpa perlu prompt/command lagi)

1. Install dependensi sekali:
   ```bash
   pip install -r requirements.txt
   ```

2. Edit `config.yaml`, isi folder yang mau dipantau ALESH & diarsipkan ALESSIO:
   ```yaml
   alesh:
     watch: ["/path/folder/penting"]
   alessio:
     watch: ["/path/folder/dokumen"]
     interval_hours: 6
   ```

3. Jalankan **satu launcher** untuk keduanya sekaligus:
   ```bash
   python launcher.py
   ```
   Ini akan jalan terus di background, menjalankan ALESH & ALESSIO
   bersamaan, dan **otomatis restart sendiri** kalau salah satunya crash
   tak terduga — tidak perlu diketik ulang.

4. Supaya nyala otomatis tiap komputer dinyalakan (tidak perlu buka
   terminal sama sekali), daftarkan sebagai service OS — lihat folder
   `os_service/`:
   - Linux → `os_service/alesh-alessio.service` (systemd)
   - macOS → `os_service/com.user.aleshalessio.plist` (launchd)
   - Windows → `os_service/windows_setup.md` (Task Scheduler / NSSM)

Setelah didaftarkan sebagai service OS, kedua plugin akan berjalan otonom
sepenuhnya: nyala saat boot, jalan terus di background, dan restart sendiri
kalau crash — tanpa perlu campur tangan manual lagi.

### Menjalankan satu plugin saja (opsional, untuk testing)
```bash
python -m alesh.main       # baca folder dari config.yaml otomatis
python -m alessio.main     # baca folder dari config.yaml otomatis
```
Tekan `Ctrl+C` untuk menghentikan.

## Apa yang SUDAH nyata jalan (sudah ditest)

- ALESH: scan hash file, cek kondisi perangkat (CPU/RAM/disk/baterai), deteksi
  pola perubahan file massal (indikasi ransomware) via `watchdog`.
- ALESSIO: pantau folder, kompres jadi zip, catat metadata di `index.json`,
  cari kembali berdasarkan nama file / rentang tanggal.

## Batasan jujur (supaya tidak salah ekspektasi)

1. **"Melindungi dari AGI"** — secara teknis tidak ada cara mendeteksi "AGI"
   sebagai entitas. Yang direalisasikan di `resource_guard.py` adalah
   membatasi resource proses tertentu berdasar kondisi perangkat — ini
   pendekatan yang bisa benar-benar dibangun.
2. **`blocklist_hashes.txt` masih kosong** — untuk deteksi malware sungguhan,
   perlu diisi dari sumber hash publik (MalwareBazaar, VirusTotal API, dsb).
   Kerangka kodenya sudah siap menerima itu.
4. **"Pusat data"** di ALESSIO masih simulasi folder lokal
   (`alessio/archive_store/`). Untuk cloud sungguhan, ganti isi fungsi
   `upload_to_datacenter()` di `archiver.py` dengan API S3/Google Drive/dst.
5. **Pencarian ALESSIO** saat ini berbasis metadata (nama file, tanggal),
   belum semantik (isi dokumen). Untuk itu perlu tambahan: embedding model +
   vector database (langkah lanjutan, bukan bagian starter kit ini).

## Roadmap lanjutan yang disarankan

| Prioritas | Item | Kenapa |
|---|---|---|
| Tinggi | Isi blocklist hash dari feed nyata | ALESH baru berguna kalau punya data malware |
| Tinggi | Kalibrasi threshold `behavior_monitor.py` | Supaya tidak banyak false positive di pemakaian nyata |
| Sedang | Integrasi `upload_to_datacenter` ke cloud sungguhan | Supaya arsip benar tersimpan di luar perangkat |
| Sedang | UI tray/dashboard kecil | Supaya pengguna awam bisa lihat status tanpa buka terminal |
| Rendah | Pencarian semantik (embedding) | Peningkatan fitur "AI membantu cari info" |
