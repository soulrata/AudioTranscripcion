@echo off
echo ===================================================
echo     Constructor de Transcriptor Pro (PyInstaller)
echo ===================================================

REM 1. Check for FFmpeg assets
if not exist "assets\ffmpeg.exe" (
    echo [ADVERTENCIA] No se encontro assets\ffmpeg.exe
    echo Intentando buscar en el sistema...
    where ffmpeg > temp_ffmpeg_loc.txt
    set /p FFMPEG_LOC=<temp_ffmpeg_loc.txt
    del temp_ffmpeg_loc.txt
    
    if "%FFMPEG_LOC%"=="" (
        echo [ERROR] FFmpeg no encontrado en assets/ ni en PATH.
        echo Por favor descarga ffmpeg.exe y ponlo en la carpeta 'assets'.
        echo.
        exit /b 1
    ) else (
        echo Copiando ffmpeg del sistema: %FFMPEG_LOC%
        copy "%FFMPEG_LOC%" "assets\ffmpeg.exe"
    )
)

if not exist "assets\ffprobe.exe" (
    echo [ADVERTENCIA] No se encontro assets\ffprobe.exe
    echo Intentando buscar en el sistema...
    where ffprobe > temp_ffprobe_loc.txt
    set /p FFPROBE_LOC=<temp_ffprobe_loc.txt
    del temp_ffprobe_loc.txt
    
    if "%FFPROBE_LOC%"=="" (
        echo [ERROR] FFprobe no encontrado en assets/ ni en PATH.
        echo Por favor descarga ffprobe.exe y ponlo en la carpeta 'assets'.
        echo.
        exit /b 1
    ) else (
        echo Copiando ffprobe del sistema: %FFPROBE_LOC%
        copy "%FFPROBE_LOC%" "assets\ffprobe.exe"
    )
)

REM 2. Install PyInstaller if missing
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo Instalando PyInstaller...
    pip install pyinstaller
)

REM 3. Build
echo Generando ejecutable...
echo Esto puede tardar unos minutos.

pyinstaller --noconfirm --clean ^
    --onefile --windowed ^
    --name "TranscriptorPro" ^
    --add-data "assets/ffmpeg.exe;assets" ^
    --add-data "assets/ffprobe.exe;assets" ^
    --collect-all "faster_whisper" ^
    --hidden-import "faster_whisper" ^
    --hidden-import "scipy.special.cython_special" ^
    main.py

if %errorlevel% neq 0 (
    echo [ERROR] Fallo la construccion.
    echo.
    exit /b 1
)

echo.
echo ===================================================
echo   CONSTRUCCION EXITOSA!
echo   El ejecutable esta en: dist\TranscriptorPro.exe
echo ===================================================
echo.
