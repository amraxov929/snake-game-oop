"""
build.py – PyInstaller ile .exe oluşturma betiği
================================================
Kullanım:
    python build.py

Gereksinimler:
    pip install pyinstaller

Bu betik:
1. PyInstaller ile game.py'yi tek exe'ye dönüştürür
2. Oluşan exe'yi installer/ dizinine taşır
3. NSIS için hazır hale getirir
"""

import os
import sys
import shutil
import subprocess

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
SRC_DIR     = os.path.join(BASE_DIR, "src")
DIST_DIR    = os.path.join(BASE_DIR, "dist")
INST_DIR    = os.path.join(BASE_DIR, "installer")
GAME_PY     = os.path.join(SRC_DIR, "game.py")
OUTPUT_NAME = "snake_game"


def build():
    print("=" * 55)
    print("  Snake Oyunu – PyInstaller Build")
    print("=" * 55)

    # PyInstaller kurulu mu?
    try:
        import PyInstaller
        print(f"✓ PyInstaller {PyInstaller.__version__} bulundu.")
    except ImportError:
        print("✗ PyInstaller kurulu değil. Kuruluyor...")
        subprocess.check_call([sys.executable, "-m", "pip",
                                "install", "pyinstaller"])

    # Temizle
    for d in ["build", "dist", "__pycache__"]:
        full = os.path.join(BASE_DIR, d)
        if os.path.exists(full):
            shutil.rmtree(full)
            print(f"  Temizlendi: {d}")

    # PyInstaller komutu
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",               # tek exe
        "--windowed",              # konsol penceresi yok
        "--name", OUTPUT_NAME,
        "--distpath", DIST_DIR,
        "--workpath", os.path.join(BASE_DIR, "build"),
        "--specpath", BASE_DIR,
        "--add-data", f"{SRC_DIR};src",
        "--clean",
        GAME_PY,
    ]

    print("\n▸ PyInstaller çalıştırılıyor...")
    result = subprocess.run(cmd, cwd=BASE_DIR)

    if result.returncode == 0:
        exe_src = os.path.join(DIST_DIR, f"{OUTPUT_NAME}.exe")
        exe_dst = os.path.join(INST_DIR, "dist", f"{OUTPUT_NAME}.exe")
        os.makedirs(os.path.join(INST_DIR, "dist"), exist_ok=True)

        if os.path.exists(exe_src):
            shutil.copy2(exe_src, exe_dst)
            size_mb = os.path.getsize(exe_dst) / (1024 * 1024)
            print(f"\n✅ Build başarılı!")
            print(f"   Çıktı: {exe_dst}")
            print(f"   Boyut: {size_mb:.1f} MB")
            print("\nSonraki adım:")
            print("   NSIS ile installer.nsi betiğini derleyin:")
            print("   makensis installer\\installer.nsi")
        else:
            print(f"✗ Exe bulunamadı: {exe_src}")
    else:
        print(f"✗ Build başarısız (returncode={result.returncode})")
        sys.exit(1)


if __name__ == "__main__":
    build()
