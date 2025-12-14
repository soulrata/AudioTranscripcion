import os
import subprocess
import json
import sys
import math
import shutil
from pathlib import Path

class AudioUtils:
    def __init__(self, ffmpeg_path=None):
        self.ffmpeg_path = ffmpeg_path or self._find_ffmpeg()
        self.ffprobe_path = self._find_ffprobe()

    def _find_ffmpeg(self):
        # Check assets folder first (for packaged app)
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        embedded_path = os.path.join(base_path, 'assets', 'ffmpeg.exe')
        if os.path.exists(embedded_path):
            return embedded_path
            
        # Check system path
        path = shutil.which("ffmpeg")
        if path:
            return path
            
        raise FileNotFoundError("FFmpeg executable not found. Please ensure it is installed or in the assets folder.")

    def _find_ffprobe(self):
        # Similar logic for ffprobe
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        embedded_path = os.path.join(base_path, 'assets', 'ffprobe.exe')
        if os.path.exists(embedded_path):
            return embedded_path
            
        path = shutil.which("ffprobe")
        if path:
            return path
            
        raise FileNotFoundError("FFprobe executable not found.")

    def get_audio_duration(self, file_path):
        """Get duration in seconds using ffprobe."""
        cmd = [
            self.ffprobe_path,
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            file_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            return float(data['format']['duration'])
        except Exception as e:
            print(f"Error getting duration: {e}")
            raise

    def convert_to_wav_16k(self, input_path, output_path):
        """Convert any audio/video to WAV 16kHz Mono for Whisper."""
        cmd = [
            self.ffmpeg_path,
            "-y",                   # Overwrite
            "-i", input_path,
            "-ar", "16000",         # Sample rate 16k
            "-ac", "1",             # Mono
            "-c:a", "pcm_s16le",    # Codec
            output_path
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def split_audio(self, file_path, segment_time=600, overlap=30, output_dir="temp_chunks"):
        """
        Split audio into chunks with overlap.
        segment_time: duration of each chunk in seconds (default 10 mins).
        overlap: overlap in seconds (default 30s).
        Returns list of chunk paths.
        """
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        duration = self.get_audio_duration(file_path)
        chunks = []
        
        # We need to perform the split. 
        # Using segment muxer with overlap is tricky in pure ffmpeg.
        # A robust way is to use explicit start/duration commands for each chunk.
        
        num_segments = math.ceil(duration / (segment_time - overlap))
        
        current_start = 0
        idx = 0
        
        while current_start < duration:
            # Calculate actual segment duration to include overlap
            # But we want the "step" to be segment_time - overlap
            
            # Actually, standard approach:
            # Chunk 0: 0 to 600
            # Chunk 1: 570 to 1170 (starts at 600 - 30)
            
            # Start time is straightforward
            start_time = max(0, idx * (segment_time - overlap))
            
            # If we are past the end, break
            if start_time >= duration:
                break
                
            chunk_filename = os.path.join(output_dir, f"chunk_{idx:03d}.wav")
            
            # Determine duration of this clip
            # We want to extract 'segment_time' seconds, unless it goes past EOF
            
            cmd = [
                self.ffmpeg_path,
                "-y",
                "-ss", str(start_time),
                "-i", file_path,
                "-t", str(segment_time),
                "-ar", "16000",
                "-ac", "1",
                "-c:a", "pcm_s16le",
                chunk_filename
            ]
            
            try:
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                chunks.append({
                    "path": chunk_filename,
                    "start_time": start_time,
                    "duration": self.get_audio_duration(chunk_filename), # verify actual output
                    "index": idx
                })
            except subprocess.CalledProcessError as e:
                print(f"Error creating chunk {idx}: {e}")
                
            idx += 1
            current_start = start_time + segment_time # just for loop safety check, though we use idx
            
        return chunks

if __name__ == "__main__":
    # Test stub
    print("AudioUtils module ready.")
