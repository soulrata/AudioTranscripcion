# Transcriptor Pro

**Transcriptor Pro** es una aplicación de escritorio diseñada para transcribir archivos de audio y video de larga duración de manera eficiente, utilizando inteligencia artificial local (Faster Whisper).

## Características Principales

*   **Transcripción Local**: Privacidad total, sin subir archivos a la nube.
*   **Soporte de Larga Duración**: Maneja archivos grandes dividiéndolos automáticamente en fragmentos seguros.
*   **Interfaz Intuitiva**: Arrastrar y soltar (Drag & Drop).
*   **Formatos Compatibles**: MP3, WAV, M4A, FLAC, MP4.
*   **Sin Dependencias de Internet**: Funciona completamente offline una vez instalados los modelos.

## Requisitos del Sistema

*   **Sistema Operativo**: Windows 10/11.
*   **Dependencias**: 
    *   Python 3.10 o superior.
    *   FFmpeg (incluido script de instalación).

## Instalación y Ejecución (Código Fuente)

1.  **Clonar el repositorio:**
    ```bash
    git clone <tu-repositorio-url>
    cd AudioTranscripcion
    ```

2.  **Instalar dependencias de Python:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configurar FFmpeg:**
    *   Ejecuta el script `setup_ffmpeg.ps1` con PowerShell para descargar configurar FFmpeg automáticamente en la carpeta `assets/`, O
    *   Descarga `ffmpeg.exe` y `ffprobe.exe` manualmente y colócalos en la carpeta `assets/`.

4.  **Ejecutar la aplicación:**
    ```bash
    python main.py
    ```

## Generar Ejecutable (.exe)

Si deseas empaquetar la aplicación para distribuirla:

1.  Asegúrate de tener las dependencias instaladas.
2.  Ejecuta el script de construcción:
    ```cmd
    build_exe.bat
    ```
3.  El ejecutable se generará en la carpeta `dist/TranscriptorPro.exe`.

## Tecnologías Utilizadas

*   [Python](https://www.python.org/)
*   [PySide6 (Qt)](https://doc.qt.io/qtforpython/)
*   [Faster-Whisper](https://github.com/guillaumekln/faster-whisper)
*   [FFmpeg](https://ffmpeg.org/)

## Créditos

Desarrollado por **Liao Miguel**  
Contacto: liaomiguel@gmail.com  
© 2026
