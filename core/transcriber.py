import os
import time
import json
# from faster_whisper import WhisperModel # Uncomment when running with dependencies
# For prototyping without actual library installed, we might need a mock or just standard import
try:
    from faster_whisper import WhisperModel
except ImportError:
    class WhisperModel:
        def __init__(self, *args, **kwargs): pass
        def transcribe(self, *args, **kwargs): return [], {}

class TranscriptionManager:
    def __init__(self, model_size="small", device="cpu", compute_type="int8"):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.model = None

    def load_model(self):
        if not self.model:
            print(f"Loading Whisper model: {self.model_size} on {self.device}...")
            # In production app, logic to find local model path if offline
            self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
            print("Model loaded.")

    def transcribe_chunk(self, chunk_path, prompt=None):
        """
        Transcribe a single audio chunk.
        """
        if not self.model:
            self.load_model()
            
        segments, info = self.model.transcribe(
            chunk_path,
            beam_size=5,
            initial_prompt=prompt,
            vad_filter=True,
            vad_parameters=dict(min_silence_duration_ms=500)
        )
        
        # Generator to list to allow serializing
        result_segments = []
        for segment in segments:
            result_segments.append({
                "start": segment.start,
                "end": segment.end,
                "text": segment.text
            })
            
        return result_segments

    def process_queue(self, chunks_queue, progress_callback=None):
        """
        Process a list of chunks.
        chunks_queue: list of dicts from AudioUtils check.
        progress_callback: function(current_idx, total, text_segment)
        """
        results = []
        total = len(chunks_queue)
        
        # Context prompt for continuity
        last_text_context = ""
        
        for i, chunk in enumerate(chunks_queue):
            print(f"Processing chunk {i+1}/{total}: {chunk['path']}")
            
            # Use last few words as prompt for next chunk to keep context/style
            prompt = last_text_context[-200:] if last_text_context else None
            
            chunk_segments = self.transcribe_chunk(chunk['path'], prompt=prompt)
            
            # Post-processing for overlap:
            # If this is not the first chunk, and we have overlap...
            # The chunk audio actually started 'overlap' seconds earlier than the 'official' join point.
            # But here we just store the raw segments relative to the chunk start.
            # The Merger will handle the time offsets.
            
            chunk_result = {
                "chunk_index": chunk['index'],
                "start_offset": chunk['start_time'], # Global time where this chunk started
                "segments": chunk_segments
            }
            results.append(chunk_result)
            
            # Update context
            if chunk_segments:
                last_text_context += " " + " ".join([s['text'] for s in chunk_segments])
            
            if progress_callback:
                progress_callback(i + 1, total, f"Chunk {i+1} finished")
                
        return results
