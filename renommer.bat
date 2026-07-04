@echo off
setlocal EnableExtensions
set "SOURCE=%~dp0"
set "SOURCE_BAT=%~f0"

for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "[Environment]::GetFolderPath('MyDocuments')"`) do set "DOCS=%%i"
set "INSTALL_DIR=%DOCS%\Renommage IA"
set "SCRIPT=%INSTALL_DIR%\renommer_fichiers.py"
set "BAT=%INSTALL_DIR%\renommer.bat"

if "%~1"=="" goto :installer
if /i "%~1"=="--reinstaller" goto :installer

if not exist "%SCRIPT%" (
    echo Installation introuvable. Double-cliquez sur renommer.bat pour installer.
    pause
    exit /b 1
)

for /f "delims=" %%i in ('where python 2^>nul') do set "PYTHON=%%i" & goto :run
echo Python introuvable. Installez Python puis relancez.
pause
exit /b 1

:run
if /i "%~1"=="--executer" (
    echo Aucun fichier selectionne.
    pause
    exit /b 1
)
"%PYTHON%" "%SCRIPT%" %*
echo.
pause
exit /b %ERRORLEVEL%

:installer
echo.
echo Installation dans : %INSTALL_DIR%
echo.

if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

if /i not "%~dp0"=="%INSTALL_DIR%\" (
    copy /Y "%SOURCE%renommer_fichiers.py" "%SCRIPT%" >nul
    if errorlevel 1 (
        echo Erreur : impossible de copier renommer_fichiers.py
        pause
        exit /b 1
    )
    copy /Y "%SOURCE_BAT%" "%BAT%" >nul
    if errorlevel 1 (
        echo Erreur : impossible de copier renommer.bat
        pause
        exit /b 1
    )
) else (
    echo Fichiers deja dans le dossier d'installation.
)

for /f "delims=" %%i in ('where python 2^>nul') do set "PYTHON=%%i" & goto :install
echo Python introuvable. Installez Python puis relancez.
pause
exit /b 1

:install
echo Nettoyage des anciennes entrees...
call :nettoyer "*"
call :nettoyer "Directory"
call :nettoyer "SystemFileAssociations\.pdf"
call :nettoyer "SystemFileAssociations\.docx"
call :nettoyer "SystemFileAssociations\.txt"
call :nettoyer "SystemFileAssociations\.md"

echo Enregistrement du menu contextuel global...
call :menu "*"
call :menu "Directory"
call :menu "SystemFileAssociations\.pdf"
call :menu "SystemFileAssociations\.docx"
call :menu "SystemFileAssociations\.txt"
call :menu "SystemFileAssociations\.md"

echo Ajout au PATH utilisateur...
powershell -NoProfile -Command "$d='%INSTALL_DIR%'; $u=[Environment]::GetEnvironmentVariable('Path','User'); if ($u -notlike ('*'+$d+'*')) { [Environment]::SetEnvironmentVariable('Path', ($u.TrimEnd(';')+';'+$d), 'User') }"

echo.
echo ========================================
echo   Installation terminee !
echo ========================================
echo.
echo Dossier : %INSTALL_DIR%
echo.
echo Clic droit ^(1 ou plusieurs fichiers^) ^> Afficher d'autres options
echo   ^> Renommer avec IA - Apercu / Appliquer
echo.
pause
exit /b 0

:nettoyer
reg delete "HKCU\Software\Classes\%~1\shell\RenommerIA" /f >nul 2>&1
reg delete "HKCU\Software\Classes\%~1\shell\RenommerIA_Apercu" /f >nul 2>&1
reg delete "HKCU\Software\Classes\%~1\shell\RenommerIA_Appliquer" /f >nul 2>&1
exit /b 0

:menu
reg add "HKCU\Software\Classes\%~1\shell\RenommerIA_Apercu" /ve /d "Renommer avec IA - Apercu" /f >nul
reg add "HKCU\Software\Classes\%~1\shell\RenommerIA_Apercu" /v "Icon" /d "shell32.dll,70" /f >nul
reg add "HKCU\Software\Classes\%~1\shell\RenommerIA_Apercu" /v "MultiSelectModel" /d "Document" /f >nul
reg add "HKCU\Software\Classes\%~1\shell\RenommerIA_Apercu\command" /ve /d "cmd.exe /c \"\"%BAT%\" \"%%1\" \"%%2\" \"%%3\" \"%%4\" \"%%5\" \"%%6\" \"%%7\" \"%%8\" \"%%9\"\"" /f >nul
reg add "HKCU\Software\Classes\%~1\shell\RenommerIA_Appliquer" /ve /d "Renommer avec IA - Appliquer" /f >nul
reg add "HKCU\Software\Classes\%~1\shell\RenommerIA_Appliquer" /v "Icon" /d "shell32.dll,70" /f >nul
reg add "HKCU\Software\Classes\%~1\shell\RenommerIA_Appliquer" /v "MultiSelectModel" /d "Document" /f >nul
reg add "HKCU\Software\Classes\%~1\shell\RenommerIA_Appliquer\command" /ve /d "cmd.exe /c \"\"%BAT%\" \"%%1\" \"%%2\" \"%%3\" \"%%4\" \"%%5\" \"%%6\" \"%%7\" \"%%8\" \"%%9\" --executer\"" /f >nul
exit /b 0
