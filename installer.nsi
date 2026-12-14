; ================================================================
; SNAKE OYUNU – NSIS Kurulum Betiği
; Nesne Tabanlı Programlama Projesi
; ================================================================
; Bu betik NSIS (Nullsoft Scriptable Install System) ile
; .exe kurulum paketi oluşturmak için kullanılır.
; Derleme: makensis installer.nsi
; ================================================================

!define APP_NAME        "SnakeGame"
!define APP_DISPLAY     "Snake Oyunu (OOP Projesi)"
!define APP_VERSION     "1.0.0"
!define APP_PUBLISHER   "OOP Proje"
!define APP_EXEC        "snake_game.exe"
!define INSTALL_REG_KEY "SOFTWARE\OOPProject\SnakeGame"
!define UNINSTALL_KEY   "SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}"

; ── Genel Ayarlar ─────────────────────────────────────────────
Name            "${APP_DISPLAY}"
OutFile         "SnakeGame_Setup_v${APP_VERSION}.exe"
InstallDir      "$PROGRAMFILES\${APP_NAME}"
InstallDirRegKey HKLM "${INSTALL_REG_KEY}" "InstallPath"
RequestExecutionLevel admin
SetCompressor    lzma
ShowInstDetails  show
ShowUnInstDetails show

; ── Arayüz ────────────────────────────────────────────────────
!include "MUI2.nsh"
!define MUI_ABORTWARNING
!define MUI_ICON   "${NSISDIR}\Contrib\Graphics\Icons\modern-install.ico"
!define MUI_UNICON "${NSISDIR}\Contrib\Graphics\Icons\modern-uninstall.ico"
!define MUI_WELCOMEFINISHPAGE_BITMAP "${NSISDIR}\Contrib\Graphics\Wizard\win.bmp"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_BITMAP "${NSISDIR}\Contrib\Graphics\Header\nsis.bmp"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "Turkish"

; ── TEKİL KURULUM KONTROLÜ ────────────────────────────────────
Function .onInit
    ; 1. Kontrol – Registry (HKLM)
    ReadRegStr $0 HKLM "${INSTALL_REG_KEY}" "InstallID"
    StrCmp $0 "" CheckHKCU AlreadyInstalled

    CheckHKCU:
    ; 2. Kontrol – Registry (HKCU)
    ReadRegStr $0 HKCU "${INSTALL_REG_KEY}" "InstallID"
    StrCmp $0 "" CheckLockFile AlreadyInstalled

    CheckLockFile:
    ; 3. Kontrol – Lock dosyası (%PROGRAMDATA%\SnakeGame\install.lock)
    IfFileExists "$APPDATA\..\..\..\ProgramData\${APP_NAME}\install.lock" AlreadyInstalled ContinueInstall

    ContinueInstall:
    Return

    AlreadyInstalled:
    MessageBox MB_ICONSTOP|MB_OK \
        "Bu uygulama daha önce bu sisteme kurulmuştur.$\n$\n\
Kurulum ID: $0$\n$\n\
Uygulama sistemden kaldırılmış olsa dahi, aynı kurulum$\n\
paketi bir daha çalıştırılamaz. Lütfen farklı bir$\n\
kurulum paketi kullanın." /SD IDOK
    Abort
FunctionEnd

; ── Ana Kurulum Bölümü ────────────────────────────────────────
Section "Ana Uygulama" SecMain
    SectionIn RO   ; zorunlu bölüm

    SetOutPath "$INSTDIR"

    ; Dosyaları kopyala
    File "dist\${APP_EXEC}"
    File "src\game.py"
    File "README.txt"
    File "LICENSE.txt"

    ; Kısayollar
    CreateDirectory "$SMPROGRAMS\${APP_DISPLAY}"
    CreateShortCut  "$SMPROGRAMS\${APP_DISPLAY}\${APP_DISPLAY}.lnk" \
                    "$INSTDIR\${APP_EXEC}"
    CreateShortCut  "$SMPROGRAMS\${APP_DISPLAY}\Kaldır.lnk" \
                    "$INSTDIR\uninstall.exe"
    CreateShortCut  "$DESKTOP\${APP_DISPLAY}.lnk" \
                    "$INSTDIR\${APP_EXEC}"

    ; Kaldırma programı
    WriteUninstaller "$INSTDIR\uninstall.exe"

    ; ── TEKİL KURULUM KİLİDİ YAZ ──────────────────────────────
    ; UUID oluştur (GUID plugin gerektirir; alternatif: timestamp)
    ; Burada timestamp + hostname kullanıyoruz
    !ifdef NSIS_MAX_STRLEN
        StrCpy $R0 "$COMPUTERNAME-$USERNAME"
    !else
        StrCpy $R0 "ID-$COMPUTERNAME"
    !endif

    ; Registry'e yaz (HKLM – birincil)
    WriteRegStr HKLM "${INSTALL_REG_KEY}" "InstallID"    "$R0"
    WriteRegStr HKLM "${INSTALL_REG_KEY}" "InstallDate"  "$EXEDIR"
    WriteRegStr HKLM "${INSTALL_REG_KEY}" "InstallPath"  "$INSTDIR"
    WriteRegStr HKLM "${INSTALL_REG_KEY}" "AppVersion"   "${APP_VERSION}"

    ; Registry'e yaz (HKCU – yedek)
    WriteRegStr HKCU "${INSTALL_REG_KEY}" "InstallID"    "$R0"

    ; Program Ekle/Kaldır kaydı
    WriteRegStr   HKLM "${UNINSTALL_KEY}" "DisplayName"     "${APP_DISPLAY}"
    WriteRegStr   HKLM "${UNINSTALL_KEY}" "DisplayVersion"  "${APP_VERSION}"
    WriteRegStr   HKLM "${UNINSTALL_KEY}" "Publisher"       "${APP_PUBLISHER}"
    WriteRegStr   HKLM "${UNINSTALL_KEY}" "InstallLocation" "$INSTDIR"
    WriteRegStr   HKLM "${UNINSTALL_KEY}" "UninstallString" "$INSTDIR\uninstall.exe"
    WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoModify"        1
    WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoRepair"        1

    ; Lock dosyasını yaz (kalıcı – uninstaller silmez)
    CreateDirectory "$APPDATA\..\..\..\ProgramData\${APP_NAME}"
    FileOpen  $1 "$APPDATA\..\..\..\ProgramData\${APP_NAME}\install.lock" w
    FileWrite $1 '{"install_id":"$R0","app":"${APP_NAME}","version":"${APP_VERSION}"}'
    FileClose $1

SectionEnd

; ── Kaldırma Bölümü ───────────────────────────────────────────
Section "Uninstall"
    ; Dosyaları sil
    Delete "$INSTDIR\${APP_EXEC}"
    Delete "$INSTDIR\game.py"
    Delete "$INSTDIR\README.txt"
    Delete "$INSTDIR\LICENSE.txt"
    Delete "$INSTDIR\uninstall.exe"
    RMDir  "$INSTDIR"

    ; Kısayolları sil
    Delete "$SMPROGRAMS\${APP_DISPLAY}\${APP_DISPLAY}.lnk"
    Delete "$SMPROGRAMS\${APP_DISPLAY}\Kaldır.lnk"
    RMDir  "$SMPROGRAMS\${APP_DISPLAY}"
    Delete "$DESKTOP\${APP_DISPLAY}.lnk"

    ; Registry'i sil (Program Ekle/Kaldır kaydı)
    DeleteRegKey HKLM "${UNINSTALL_KEY}"
    DeleteRegKey HKLM "${INSTALL_REG_KEY}"
    DeleteRegKey HKCU "${INSTALL_REG_KEY}"

    ; NOT: ProgramData\SnakeGame\install.lock kasıtlı olarak SİLİNMEZ
    ; Bu, tekil kurulum kontrolünün devam etmesini sağlar.

SectionEnd

; ── Bölüm Açıklamaları ─────────────────────────────────────────
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecMain} \
        "Snake Oyunu çalıştırılabilir dosyası ve kaynaklar."
!insertmacro MUI_FUNCTION_DESCRIPTION_END
