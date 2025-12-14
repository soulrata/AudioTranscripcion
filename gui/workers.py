import os
import traceback
try:
    from PySide6.QtCore import QThread, Signal, QObject
except ImportError:
    # Dummy for logic verification without PySide6 installed
    class QObject: pass
    class QThread(QObject):
        def __init__(self): super().__init__()
        def start(self): self.run()
    def Signal(*args): return None

from core.audio_utils import AudioUtils
from core.transcriber import TranscriptionManager
from core.merger import TextMerger

class TranscriptionWorker(QThread):
    # Signals
    progress_signal = Signal(str, int)  # status_message, progress_percent
    chunk_progress_signal = Signal(int, int) # current_chunk, total_chunks
    finished_signal = Signal(str)       # output_file_path
    error_signal = Signal(str)          # error_message
    
    def __init__(self, file_path, model_size, device):
        super().__init__()
        self.file_path = file_path
        self.model_size = model_size
        self.device = device
        self.is_running = True

    def run(self):
        try:
            self.progress_signal.emit("Inicializando...", 0)
            
            # 1. Setup
            utils = AudioUtils()
            transcriber = TranscriptionManager(model_size=self.model_size, device=self.device)
            
            # 2. Analyze & Split
            self.progress_signal.emit("Analizando y dividiendo audio...", 5)
            # Use 10 min chunks (600s) with 30s overlap
            chunks = utils.split_audio(self.file_path, segment_time=600, overlap=30)
            
            if not self.is_running: return

            self.progress_signal.emit(f"Audio dividido en {len(chunks)} fragmentos.", 10)
            
            # 3. Transcribe
            self.progress_signal.emit("Cargando modelo Whisper...", 15)
            transcriber.load_model()
            
            def on_progress(current, total, msg):
                if not self.is_running: raise InterruptedError
                # Map chunk progress (15% to 90%)
                percent = 15 + int((current / total) * 75)
                self.progress_signal.emit(f"Transcribiendo fragmento {current}/{total}...", percent)
                self.chunk_progress_signal.emit(current, total)

            results = transcriber.process_queue(chunks, progress_callback=on_progress)
            
            if not self.is_running: return

            # 4. Merge
            self.progress_signal.emit("Unificando texto...", 95)
            base_name = os.path.splitext(self.file_path)[0]
            output_file = f"{base_name}_transcription.txt"
            
            TextMerger.merge_results(results, output_file)
            
            # Cleanup temp files
            # (In a real app, maybe keep them until success is confirmed, but here we clean)
            for chunk in chunks:
                try:
                    os.remove(chunk['path'])
                except: pass
            # Try to remove temp dir if empty
            try:
                os.rmdir(os.path.dirname(chunks[0]['path']))
            except: pass

            self.progress_signal.emit("Completado.", 100)
            self.finished_signal.emit(output_file)
            
        except InterruptedError:
            self.progress_signal.emit("Cancelado por el usuario.", 0)
        except Exception as e:
            err_msg = f"Error: {str(e)}\n{traceback.format_exc()}"
            print(err_msg)
            self.error_signal.emit(str(e))
    
    def stop(self):
        self.is_running = False
