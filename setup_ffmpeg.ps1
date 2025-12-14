$ErrorActionPreference = "Stop"

Write-Host "Iniciando descarga de FFmpeg (puede tardar unos minutos)..." -ForegroundColor Cyan

# Define URLs and paths
$ffmpegUrl = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
$zipPath = "ffmpeg.zip"
$tempDir = "ffmpeg_temp"
$assetsDir = "assets"

# Create assets directory if it doesn't exist
if (!(Test-Path -Path $assetsDir)) {
    New-Item -ItemType Directory -Path $assetsDir | Out-Null
    Write-Host "Carpeta 'assets' creada." -ForegroundColor Green
}

# Download
Write-Host "Descargando desde $ffmpegUrl ..."
Invoke-WebRequest -Uri $ffmpegUrl -OutFile $zipPath

# Extract
Write-Host "Extrayendo archivos..."
Expand-Archive -Path $zipPath -DestinationPath $tempDir -Force

# Find and move binaries
$binaries = Get-ChildItem -Path $tempDir -Recurse -Include "ffmpeg.exe", "ffprobe.exe"

if ($binaries.Count -eq 0) {
    Write-Error "No se encontraron los binarios de FFmpeg en el archivo descargado."
    exit 1
}

foreach ($bin in $binaries) {
    $dest = Join-Path $assetsDir $bin.Name
    Move-Item -Path $bin.FullName -Destination $dest -Force
    Write-Host "Instalado: $($bin.Name)" -ForegroundColor Green
}

# Cleanup
Write-Host "Limpiando archivos temporales..."
Remove-Item $zipPath -Force
Remove-Item $tempDir -Recurse -Force

Write-Host "------------------------------------------------"
Write-Host "EXITO: FFmpeg instalado correctamente en assets/" -ForegroundColor Cyan
Write-Host "Ahora puedes ejecutar 'build_exe.bat'"
Write-Host "------------------------------------------------"
Start-Sleep -Seconds 3
