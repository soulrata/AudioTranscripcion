import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QLabel, QPushButton, QProgressBar, QFileDialog, QMessageBox, QFrame)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont, QDragEnterEvent, QDropEvent

from gui.workers import TranscriptionWorker

class DropArea(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setText("\n\nArrastra tu archivo de audio/video aquí\n\nO haz clic para seleccionar\n\n")
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed #aaa;
                border-radius: 10px;
                color: #555;
                font-size: 16px;
                background-color: #f9f9f9;
            }
            QLabel:hover {
                border-color: #66afe9;
                background-color: #eef7ff;
            }
        """)
        self.setAcceptDrops(True)
        self.main_window = parent

    def mousePressEvent(self, event):
        file_path, _ = QFileDialog.getOpenFileName(self, "Seleccionar Audio", "", "Audio/Video (*.mp3 *.wav *.m4a *.flac *.mp4)")
        if file_path and self.main_window:
            self.main_window.set_file(file_path)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if self.main_window:
                self.main_window.set_file(file_path)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Transcriptor Pro - Modo Bestia")
        self.resize(600, 500)
        
        # Central Widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        # Title
        title = QLabel("Transcriptor de Audio de Larga Duraci\u00f3n")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 18, QFont.Bold))
        layout.addWidget(title)

        # Drop Zone
        self.drop_area = DropArea(self)
        self.drop_area.setFixedHeight(200)
        layout.addWidget(self.drop_area)

        # File Info
        self.file_label = QLabel("Ning\u00fan archivo seleccionado")
        self.file_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.file_label)

        # Controls Layout
        self.btn_transcribe = QPushButton("INICIAR TRANSCRIPCI\u00d3N")
        self.btn_transcribe.setFixedHeight(50)
        self.btn_transcribe.setEnabled(False)
        self.btn_transcribe.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; 
                color: white; 
                border-radius: 5px; 
                font-weight: bold; 
                font-size: 14px;
            }
            QPushButton:disabled {
                background-color: #ccc;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.btn_transcribe.clicked.connect(self.start_transcription)
        layout.addWidget(self.btn_transcribe)

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setAlignment(Qt.AlignCenter)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #666;")
        layout.addWidget(self.status_label)

        # Credits
        credits_label = QLabel("Desarrollado por Liao Miguel \u00b7 \u00a9 2026 \u00b7 liaomiguel@gmail.com")
        credits_label.setAlignment(Qt.AlignCenter)
        credits_label.setStyleSheet("color: #888; font-size: 10px; margin-top: 10px;")
        layout.addWidget(credits_label)

        self.worker = None
        self.selected_file = None

    def set_file(self, file_path):
        self.selected_file = file_path
        self.file_label.setText(f"Archivo seleccionado: {file_path}")
        self.btn_transcribe.setEnabled(True)
        self.status_label.setText("Listo para procesar.")
        self.drop_area.setText("\n\nArchivo cargado OK\n\n")
        self.drop_area.setStyleSheet("border: 2px solid #4CAF50; border-radius: 10px; background-color: #e8f5e9;")

    def start_transcription(self):
        if not self.selected_file: return
        
        self.btn_transcribe.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.drop_area.setEnabled(False)
        
        self.worker = TranscriptionWorker(self.selected_file, model_size="base", device="cpu")
        self.worker.progress_signal.connect(self.update_progress)
        self.worker.finished_signal.connect(self.transcription_finished)
        self.worker.error_signal.connect(self.transcription_error)
        
        self.worker.start()

    def update_progress(self, msg, percent):
        self.status_label.setText(msg)
        self.progress_bar.setValue(percent)

    def transcription_finished(self, output_file):
        self.status_label.setText("PROCESO COMPLETADO EXITOSAMENTE")
        self.progress_bar.setValue(100)
        self.btn_transcribe.setEnabled(True)
        self.drop_area.setEnabled(True)
        QMessageBox.information(self, "Exito", f"Transcripci\u00f3n guardada en:\\n{output_file}")
        
    def transcription_error(self, err_msg):
        self.status_label.setText("ERROR")
        self.btn_transcribe.setEnabled(True)
        self.drop_area.setEnabled(True)
        QMessageBox.critical(self, "Error", f"Ocurri\u00f3 un error:\\n{err_msg}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
