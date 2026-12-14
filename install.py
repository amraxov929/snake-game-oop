"""
=============================================================
  SNAKE OYUNU – KURULUM PROGRAMI
  Tekil Kurulum Kontrol Mekanizması ile
=============================================================
Bu kurulum programı:
1. Oyun dosyalarını hedef dizine kopyalar
2. Windows Registry'ye kurulum kaydı yazar (HKLM ve HKCU)
3. Masaüstü kısayolu oluşturur
4. Başlat Menüsü girişi ekler
5. Kurulum ID'sini kalıcı olarak saklar

TEKİL KURULUM MEKANİZMASI:
   - Registry'de UUID tabanlı bir "InstallID" değeri saklanır
   - Bu değer sistem kaldırma aracıyla silinse bile,
     %PROGRAMDATA%\\SnakeGame\\install.lock dosyasında yedeklenir
   - Her iki konumdan biri varsa yeniden kurulum engellenir
=============================================================
"""

import os
import sys
import shutil
import uuid
import json
import datetime
import platform
import hashlib

# Windows değilse bazı modüller yoktur
IS_WINDOWS = platform.system() == "Windows"

if IS_WINDOWS:
    import winreg
    import ctypes
    import subprocess


# ─── Sabitler ────────────────────────────────
APP_NAME        = "SnakeGame"
APP_DISPLAY     = "Snake Oyunu (OOP Projesi)"
APP_VERSION     = "1.0.0"
APP_PUBLISHER   = "OOP Proje"
APP_EXEC        = "snake_game.exe" if IS_WINDOWS else "snake_game"

# Windows kurulum yolları
INSTALL_DIR_WIN = os.path.join(os.environ.get("PROGRAMFILES", "C:\\Program Files"),
                               APP_NAME)
LOCK_DIR_WIN    = os.path.join(os.environ.get("PROGRAMDATA",  "C:\\ProgramData"),
                               APP_NAME)
LOCK_FILE_WIN   = os.path.join(LOCK_DIR_WIN, "install.lock")

# Linux/Mac kurulum yolları (geliştirme/test için)
INSTALL_DIR_LIN = os.path.expanduser(f"~/.local/share/{APP_NAME}")
LOCK_FILE_LIN   = os.path.expanduser(f"~/.config/{APP_NAME}/install.lock")

# Platforma göre seç
INSTALL_DIR = INSTALL_DIR_WIN if IS_WINDOWS else INSTALL_DIR_LIN
LOCK_FILE   = LOCK_FILE_WIN   if IS_WINDOWS else LOCK_FILE_LIN

# Windows Registry yolu
REG_BASE    = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
REG_KEY     = rf"{REG_BASE}\{APP_NAME}"
REG_HKLM    = r"SOFTWARE\OOPProject\SnakeGame"   # ek kontrol kaydı
REG_INSTALL_ID = "InstallID"


# ─── Renk yardımcıları (terminal) ─────────────────────────────
def clr(text, code): return f"\033[{code}m{text}\033[0m"
def green(t):  return clr(t, "92")
def red(t):    return clr(t, "91")
def yellow(t): return clr(t, "93")
def cyan(t):   return clr(t, "96")
def bold(t):   return clr(t, "1")


# ═══════════════════════════════════════════════════════════════
# TEKİL KURULUM KONTROL MEKANİZMASI
# ═══════════════════════════════════════════════════════════════
class InstallLockManager:
    """
    Tekil kurulumu garanti eden kilitleyici sınıf.

    Çalışma prensibi (çift katmanlı kontrol):
    ┌─────────────────────────────────────────────┐
    │  Katman 1 – Windows Registry               │
    │  HKLM\\SOFTWARE\\OOPProject\\SnakeGame       │
    │  Değer: InstallID = <UUID>                  │
    ├─────────────────────────────────────────────┤
    │  Katman 2 – Dosya Sistemi (Lock Dosyası)   │
    │  %PROGRAMDATA%\\SnakeGame\\install.lock      │
    │  İçerik: JSON (uuid, tarih, hash)           │
    └─────────────────────────────────────────────┘

    Sistem kaldırma (uninstaller) yalnızca Registry'i siler.
    Lock dosyası PROGRAMDATA'da gizli kalır → yeniden kurulum engeli.
    """

    def __init__(self):
        self._install_id = None

    # ── Kontrol ────────────────────────────────
    def is_already_installed(self) -> tuple[bool, str]:
        """
        Kurulum daha önce yapılmış mı?
        Döndürür: (bool, reason_string)
        """
        # Katman 1 – Lock dosyası kontrolü
        lock_result = self._check_lock_file()
        if lock_result[0]:
            return lock_result

        # Katman 2 – Registry kontrolü (yalnızca Windows)
        if IS_WINDOWS:
            reg_result = self._check_registry()
            if reg_result[0]:
                return reg_result

        return False, ""

    def _check_lock_file(self) -> tuple[bool, str]:
        """Lock dosyasını kontrol eder."""
        if not os.path.exists(LOCK_FILE):
            return False, ""
        try:
            with open(LOCK_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            uid  = data.get("install_id", "?")
            date = data.get("installed_at", "?")
            return True, f"Lock dosyası bulundu.\n  ID: {uid}\n  Tarih: {date}"
        except Exception:
            return True, f"Lock dosyası mevcut: {LOCK_FILE}"

    def _check_registry(self) -> tuple[bool, str]:
        """Windows Registry'i kontrol eder."""
        if not IS_WINDOWS:
            return False, ""
        for hive, hive_name in [(winreg.HKEY_LOCAL_MACHINE, "HKLM"),
                                 (winreg.HKEY_CURRENT_USER,  "HKCU")]:
            try:
                key = winreg.OpenKey(hive, REG_HKLM)
                uid = winreg.QueryValueEx(key, REG_INSTALL_ID)[0]
                winreg.CloseKey(key)
                return True, f"Registry kaydı bulundu ({hive_name}).\n  ID: {uid}"
            except FileNotFoundError:
                continue
            except Exception as e:
                continue
        return False, ""

    # ── Kayıt ──────────────────────────────────
    def write_lock(self) -> str:
        """
        Kurulum kimliğini hem lock dosyasına hem registry'e yazar.
        Döndürür: oluşturulan UUID string
        """
        self._install_id = str(uuid.uuid4())
        timestamp = datetime.datetime.now().isoformat()
        machine_hash = hashlib.sha256(
            (platform.node() + platform.machine()).encode()
        ).hexdigest()[:16]

        # Katman 1 – Lock dosyası
        self._write_lock_file(timestamp, machine_hash)

        # Katman 2 – Registry
        if IS_WINDOWS:
            self._write_registry(timestamp)

        return self._install_id

    def _write_lock_file(self, timestamp: str, machine_hash: str):
        os.makedirs(os.path.dirname(LOCK_FILE), exist_ok=True)
        data = {
            "install_id":    self._install_id,
            "installed_at":  timestamp,
            "machine_hash":  machine_hash,
            "app_version":   APP_VERSION,
            "app_name":      APP_NAME,
        }
        with open(LOCK_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        # Windows'ta gizli yap
        if IS_WINDOWS:
            try:
                ctypes.windll.kernel32.SetFileAttributesW(
                    LOCK_FILE, 0x02  # FILE_ATTRIBUTE_HIDDEN
                )
            except Exception:
                pass

    def _write_registry(self, timestamp: str):
        """Registry'e InstallID ve Uninstall bilgisi yazar."""
        # Birincil key – gizli OOP kaydı
        for hive in [winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER]:
            try:
                key = winreg.CreateKey(hive, REG_HKLM)
                winreg.SetValueEx(key, REG_INSTALL_ID, 0,
                                  winreg.REG_SZ, self._install_id)
                winreg.SetValueEx(key, "InstallDate", 0,
                                  winreg.REG_SZ, timestamp)
                winreg.SetValueEx(key, "InstallPath", 0,
                                  winreg.REG_SZ, INSTALL_DIR)
                winreg.CloseKey(key)
                break
            except Exception:
                continue

        # Uninstall kaydı – Program Ekle/Kaldır'da görünür
        try:
            key = winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, REG_KEY)
            uninstaller = os.path.join(INSTALL_DIR, "uninstall.exe")
            entries = {
                "DisplayName":     APP_DISPLAY,
                "DisplayVersion":  APP_VERSION,
                "Publisher":       APP_PUBLISHER,
                "InstallLocation": INSTALL_DIR,
                "UninstallString": uninstaller,
                "InstallDate":     datetime.date.today().strftime("%Y%m%d"),
                "NoModify":        1,
                "NoRepair":        1,
            }
            for name, val in entries.items():
                vtype = winreg.REG_DWORD if isinstance(val, int) else winreg.REG_SZ
                winreg.SetValueEx(key, name, 0, vtype, val)
            winreg.CloseKey(key)
        except Exception:
            pass

    # ── Temizleme ──────────────────────────────
    def remove_lock(self):
        """Kaldırma sırasında yalnızca Registry'i siler (lock dosyası kalır!)."""
        if IS_WINDOWS:
            for hive in [winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER]:
                try:
                    winreg.DeleteKey(hive, REG_HKLM)
                except Exception:
                    pass
            try:
                winreg.DeleteKey(winreg.HKEY_LOCAL_MACHINE, REG_KEY)
            except Exception:
                pass
        # NOT: Lock dosyası kasıtlı olarak SİLİNMEZ


# ═══════════════════════════════════════════════════════════════
# KURULUM MOTORU
# ═══════════════════════════════════════════════════════════════
class Installer:
    """
    Oyun kurulum motorunu temsil eden sınıf.
    Encapsulation: tüm kurulum adımları private metotlardadır.
    """

    def __init__(self):
        self.__lock_manager = InstallLockManager()
        self.__source_dir   = os.path.dirname(os.path.abspath(__file__))
        self.__install_id   = None

    def run(self):
        """Kurulum akışını başlatır."""
        self._print_banner()
        self._check_privileges()

        # ── TEKİL KURULUM KONTROLÜ ──
        already, reason = self.__lock_manager.is_already_installed()
        if already:
            print(red("\n⛔  KURULUM ENGELLENDİ"))
            print(yellow("Bu uygulama daha önce bu sistemde kurulmuştur."))
            print(yellow(reason))
            print(yellow("\nSistemden kaldırılmış olsa dahi,"))
            print(yellow("aynı kurulum paketi bir daha çalıştırılamaz."))
            print(yellow("\nFarklı bir kurulum paketi kullanmanız gerekmektedir."))
            input("\nÇıkmak için Enter'a basın...")
            sys.exit(1)

        # ── KULLANICI ONAYI ──
        print(cyan(f"\nKurulum dizini : {INSTALL_DIR}"))
        confirm = input(bold("\nKuruluma devam etmek istiyor musunuz? [E/h]: ")).strip().lower()
        if confirm not in ("", "e", "evet", "y", "yes"):
            print(yellow("Kurulum iptal edildi."))
            sys.exit(0)

        # ── KURULUM ADIMLARI ──
        steps = [
            ("Dizinler oluşturuluyor",   self._create_directories),
            ("Dosyalar kopyalanıyor",     self._copy_files),
            ("Kısayollar oluşturuluyor",  self._create_shortcuts),
            ("Kurulum kaydı yazılıyor",   self._write_install_record),
        ]

        print()
        for label, func in steps:
            print(f"  ▸ {label}...", end=" ", flush=True)
            try:
                func()
                print(green("✓"))
            except Exception as e:
                print(red(f"✗  ({e})"))

        print(green(f"\n✅  Kurulum tamamlandı!"))
        print(cyan(f"   Kurulum ID : {self.__install_id}"))
        print(f"   Oyunu başlatmak için: {INSTALL_DIR}")
        input("\nEnter'a basarak kurulumu kapatın...")

    # ── Private metotlar ──
    def _print_banner(self):
        print(bold(cyan("""
╔══════════════════════════════════════════════╗
║          SNAKE OYUNU – KURULUM               ║
║      Nesne Tabanlı Programlama Projesi       ║
╚══════════════════════════════════════════════╝
""")))

    def _check_privileges(self):
        if IS_WINDOWS:
            if not ctypes.windll.shell32.IsUserAnAdmin():
                print(yellow("⚠  Yönetici yetkisi önerilir. Devam ediliyor..."))

    def _create_directories(self):
        os.makedirs(INSTALL_DIR, exist_ok=True)
        os.makedirs(os.path.dirname(LOCK_FILE), exist_ok=True)

    def _copy_files(self):
        src = os.path.join(self.__source_dir, "game.py")
        dst = os.path.join(INSTALL_DIR, "game.py")
        if os.path.exists(src):
            shutil.copy2(src, dst)

        # Launcher script
        launcher = os.path.join(INSTALL_DIR, "snake_game.py")
        with open(launcher, "w") as f:
            f.write("import sys, os\n")
            f.write(f"sys.path.insert(0, r'{INSTALL_DIR}')\n")
            f.write("from game import main\n")
            f.write("main()\n")

    def _create_shortcuts(self):
        if IS_WINDOWS:
            self._create_windows_shortcut()
        else:
            self._create_linux_desktop_entry()

    def _create_windows_shortcut(self):
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        shortcut_path = os.path.join(desktop, f"{APP_DISPLAY}.lnk")
        target = os.path.join(INSTALL_DIR, "snake_game.py")
        try:
            ps_cmd = (
                f'$ws=New-Object -ComObject WScript.Shell;'
                f'$s=$ws.CreateShortcut("{shortcut_path}");'
                f'$s.TargetPath="python";'
                f'$s.Arguments="{target}";'
                f'$s.WorkingDirectory="{INSTALL_DIR}";'
                f'$s.Description="{APP_DISPLAY}";'
                f'$s.Save()'
            )
            subprocess.run(["powershell", "-Command", ps_cmd],
                           capture_output=True, timeout=10)
        except Exception:
            pass

    def _create_linux_desktop_entry(self):
        apps_dir = os.path.expanduser("~/.local/share/applications")
        os.makedirs(apps_dir, exist_ok=True)
        entry = os.path.join(apps_dir, "snake_game.desktop")
        content = f"""[Desktop Entry]
Name={APP_DISPLAY}
Exec=python3 {os.path.join(INSTALL_DIR, 'snake_game.py')}
Type=Application
Categories=Game;
Comment=OOP Projesi - Snake Oyunu
"""
        with open(entry, "w") as f:
            f.write(content)
        os.chmod(entry, 0o755)

    def _write_install_record(self):
        self.__install_id = self.__lock_manager.write_lock()


# ═══════════════════════════════════════════════════════════════
# GİRİŞ NOKTASI
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    installer = Installer()
    installer.run()
