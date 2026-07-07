# Menjalankan otomatis di Windows (Task Scheduler)

Windows tidak punya file service sederhana seperti systemd/launchd, jadi
pakai Task Scheduler bawaan:

1. Buka **Task Scheduler** → klik kanan **Task Scheduler Library** →
   **Create Task...** (bukan "Create Basic Task" supaya opsinya lebih lengkap)

2. Tab **General**:
   - Name: `ALESH-ALESSIO Launcher`
   - Pilih **Run whether user is logged on or not**
   - Centang **Run with highest privileges**

3. Tab **Triggers** → **New...**:
   - Begin the task: **At startup**
   - (Opsional) centang **Repeat task if it fails**

4. Tab **Actions** → **New...**:
   - Action: **Start a program**
   - Program/script: `C:\Path\Ke\python.exe`
   - Add arguments: `launcher.py`
   - Start in: `C:\Path\Ke\ai_plugins`  (folder project ini)

5. Tab **Settings**:
   - Centang **If the task fails, restart every**: `1 minute`, coba sampai
     misalnya `999` kali (supaya mendekati "restart terus tanpa batas")

6. Klik **OK**, masukkan password akun Windows kalau diminta.

## Cek jalan atau tidak
- Buka Task Scheduler → cari task-nya → kolom **Last Run Result** harus `0x0`
- Atau cek file log di `ai_plugins/logs/` (dibuat otomatis oleh `common/logger.py`)

## Alternatif lebih "service-like": NSSM
Kalau mau benar-benar jadi Windows Service (bukan scheduled task), pakai
tool pihak ketiga **NSSM** (https://nssm.cc/):

```
nssm install ALESHALESSIO "C:\Path\Ke\python.exe" "C:\Path\Ke\ai_plugins\launcher.py"
nssm set ALESHALESSIO AppDirectory "C:\Path\Ke\ai_plugins"
nssm start ALESHALESSIO
```

Ini memberi kontrol restart-on-failure yang lebih baik dibanding Task
Scheduler biasa.
