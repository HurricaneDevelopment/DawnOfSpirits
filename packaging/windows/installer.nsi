; Dawn of Spirits – Windows telepítő (NSIS)
; Build: makensis /DVERSION=1.2.0 packaging\windows\installer.nsi
; Előfeltétel: packaging\dist\dawn-of-spirits.exe már elkészült (PyInstaller).

!ifndef VERSION
  !define VERSION "0.0.0"
!endif

Name "Dawn of Spirits"
OutFile "..\dist\DawnOfSpirits-Setup-${VERSION}.exe"
InstallDir "$PROGRAMFILES64\Dawn of Spirits"
RequestExecutionLevel admin
Icon "icon.ico"

Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles

Section "Dawn of Spirits"
  SetOutPath "$INSTDIR"
  File "..\dist\dawn-of-spirits.exe"
  File "icon.ico"

  CreateDirectory "$SMPROGRAMS\Dawn of Spirits"
  CreateShortcut "$SMPROGRAMS\Dawn of Spirits\Dawn of Spirits.lnk" "$INSTDIR\dawn-of-spirits.exe" "" "$INSTDIR\icon.ico"
  CreateShortcut "$DESKTOP\Dawn of Spirits.lnk" "$INSTDIR\dawn-of-spirits.exe" "" "$INSTDIR\icon.ico"

  WriteUninstaller "$INSTDIR\uninstall.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\DawnOfSpirits" \
    "DisplayName" "Dawn of Spirits"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\DawnOfSpirits" \
    "UninstallString" "$INSTDIR\uninstall.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\DawnOfSpirits" \
    "DisplayVersion" "${VERSION}"
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\dawn-of-spirits.exe"
  Delete "$INSTDIR\icon.ico"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Dawn of Spirits\Dawn of Spirits.lnk"
  RMDir "$SMPROGRAMS\Dawn of Spirits"
  Delete "$DESKTOP\Dawn of Spirits.lnk"
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\DawnOfSpirits"
SectionEnd
