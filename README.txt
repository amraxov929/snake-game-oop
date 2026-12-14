╔══════════════════════════════════════════════════════════╗
║              SNAKE OYUNU – OOP PROJESİ                  ║
║        Nesne Tabanlı Programlama Dönem Ödevi             ║
╚══════════════════════════════════════════════════════════╝

──────────────────────────────────────────────────────────
PROJE DOSYA YAPISI
──────────────────────────────────────────────────────────
snake_game/
│
├── src/
│   └── game.py               ← Oyun kaynak kodu (13 OOP sınıfı)
│
├── installer/
│   ├── install.py            ← Python kurulum programı
│   ├── uninstall.py          ← Python kaldırma programı
│   └── installer.nsi         ← NSIS Windows kurulum betiği
│
├── docs/
│   └── Teknik_Dokumantasyon.docx  ← Teknik belge
│
├── build.py                  ← PyInstaller EXE build betiği
└── README.txt                ← Bu dosya

──────────────────────────────────────────────────────────
GEREKSİNİMLER
──────────────────────────────────────────────────────────
• Python 3.8 veya üzeri
• tkinter (Python ile birlikte gelir – Windows/Linux/macOS)
• PyInstaller (EXE oluşturmak için): pip install pyinstaller
• NSIS 3.x (Windows kurulum paketi için): https://nsis.sourceforge.io

──────────────────────────────────────────────────────────
OYUNU DOĞRUDAN ÇALIŞTIRMA
──────────────────────────────────────────────────────────
  python src/game.py

──────────────────────────────────────────────────────────
KURULUM PROGRAMINI ÇALIŞTIRMA
──────────────────────────────────────────────────────────
  python installer/install.py

  NOT: Tekil kurulum mekanizması sayesinde bu kurulum
  programı aynı sistemde yalnızca bir kez çalıştırılabilir.
  Kaldırma sonrası bile yeniden kurulum engellenir.

──────────────────────────────────────────────────────────
EXE OLUŞTURMA (Windows)
──────────────────────────────────────────────────────────
  1. pip install pyinstaller
  2. python build.py

──────────────────────────────────────────────────────────
WINDOWS KURULUM PAKETİ OLUŞTURMA
──────────────────────────────────────────────────────────
  1. NSIS'i kurun: https://nsis.sourceforge.io
  2. EXE oluşturun: python build.py
  3. makensis installer/installer.nsi
  → SnakeGame_Setup_v1.0.0.exe oluşur

──────────────────────────────────────────────────────────
OYUN KONTROLLERI
──────────────────────────────────────────────────────────
  ↑ / W     : Yukarı
  ↓ / S     : Aşağı
  ← / A     : Sola
  → / D     : Sağa
  P         : Duraklat / Devam et
  R         : Yeniden başla (oyun sonu)
  ESC       : Ana menü
  ENTER     : Oyunu başlat

──────────────────────────────────────────────────────────
OOP PRENSİPLERİ UYGULAMA ÖZETİ
──────────────────────────────────────────────────────────
  Soyutlama    : GameObject (ABC), GameState (ABC)
  Kapsülleme   : __segments, __score, __direction (private)
  Kalıtım      : Food → BonusFood, PoisonFood
                 GameObject → Snake, Food, Wall
                 GameState → MenuState, PlayingState, ...
  Çok Biçimli  : draw(), update(), render() farklı davranış

──────────────────────────────────────────────────────────
TEKİL KURULUM MEKANİZMASI
──────────────────────────────────────────────────────────
  Çift katmanlı kontrol:
  1. %PROGRAMDATA%\SnakeGame\install.lock (kalıcı dosya)
  2. HKLM\SOFTWARE\OOPProject\SnakeGame (Registry)

  Kaldırma işlemi yalnızca Registry'i siler.
  Lock dosyası kalıcı olarak sistemde tutulur.
  Aynı kurulum paketi bir daha çalışamaz.

──────────────────────────────────────────────────────────
TEKNİK DOKÜMANTASYON
──────────────────────────────────────────────────────────
  docs/Teknik_Dokumantasyon.docx
