"""
Snake Oyunu – Kaldırma Programı (Uninstaller)
=============================================
NOT: Registry kaydı silinir, ancak install.lock dosyası
     kalıcı olarak %PROGRAMDATA% içinde tutulur.
     Bu sayede aynı kurulum paketi bir daha çalıştırılamaz.
"""

import os
import sys
import shutil
import platform

IS_WINDOWS = platform.system() == "Windows"
if IS_WINDOWS:
    import winreg
    import ctypes

APP_NAME    = "SnakeGame"
INSTALL_DIR = os.path.join(os.environ.get("PROGRAMFILES", "C:\\Program Files"), APP_NAME)
REG_KEY     = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{APP_NAME}"
REG_HKLM    = r"SOFTWARE\OOPProject\SnakeGame"


def clr(t, c): return f"\033[{c}m{t}\033[0m"
red   = lambda t: clr(t, "91")
green = lambda t: clr(t, "92")
yellow= lambda t: clr(t, "93")
bold  = lambda t: clr(t, "1")


def uninstall():
    print(bold("\n🗑  Snake Oyunu Kaldırma Programı\n"))
    confirm = input("Uygulamayı kaldırmak istediğinizden emin misiniz? [E/h]: ").strip().lower()
    if confirm not in ("", "e", "evet"):
        print(yellow("Kaldırma işlemi iptal edildi."))
        return

    # Dosyaları sil
    if os.path.exists(INSTALL_DIR):
        try:
            shutil.rmtree(INSTALL_DIR)
            print(green("✓ Kurulum dizini silindi."))
        except Exception as e:
            print(red(f"✗ Dizin silinemedi: {e}"))
    else:
        print(yellow("Kurulum dizini bulunamadı."))

    # Registry sil (Windows)
    if IS_WINDOWS:
        for hive in [winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER]:
            for key_path in [REG_KEY, REG_HKLM]:
                try:
                    winreg.DeleteKey(hive, key_path)
                    print(green(f"✓ Registry kaydı silindi: {key_path}"))
                except FileNotFoundError:
                    pass
                except Exception as e:
                    print(red(f"✗ Registry silinemedi: {e}"))

    print(yellow("\n⚠  NOT: Tekil kurulum kilidi (install.lock) sistemde kalır."))
    print(yellow("   Aynı kurulum paketi bu sistemde bir daha çalıştırılamaz."))
    print(green("\n✅ Kaldırma işlemi tamamlandı."))
    input("\nEnter'a basın...")


if __name__ == "__main__":
    uninstall()
