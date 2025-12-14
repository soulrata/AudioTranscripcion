class TextMerger:
    @staticmethod
    def merge_results(results, output_path, overlap_duration=30):
        """
        Merge chunk results into a single file.
        Handling overlap: 
        Chunk N starts at T.
        Chunk N+1 starts at T + SegmentTime - Overlap.
        
        We have the 'start_offset' for each chunk.
        Segment 'start' is relative to the chunk.
        Global Start = start_offset + segment_start.
        
        Strategy:
        Just sort all segments by Global Start time.
        If duplicates appear (due to overlap), we can try to deduplicate based on time or text.
        Simple approach: Accept all segments that start AFTER the 'start_offset' + overlap/2? 
        Or just trust the VAD and sort.
        """
        
        all_segments = []
        
        for i, res in enumerate(results):
            chunk_offset = res['start_offset'] # e.g. 0, 570, 1140...
            
            # For chunks > 0, we might want to skip the first few seconds if they are just context
            # But we used the overlap as context.
            # Let's say we trust the segments that start after (Overlap / 2) in the new chunk?
            # Or simpler: The "valid" region of a chunk is [0, SegmentTime].
            # But the next chunk covers [SegmentTime - Overlap, ...].
            # We should cut the current chunk at SegmentTime - Overlap/2 and start the next one there.
            
            # Let's just flatten with global times and sort.
            for seg in res['segments']:
                global_start = chunk_offset + seg['start']
                global_end = chunk_offset + seg['end']
                
                # Naive dedupe: if this segment is fully contained in the time range of previous segments?
                # For this prototype, I will just append everything, 
                # but in a real app better stitching is needed.
                # Let's add a "source_chunk" for debug.
                all_segments.append({
                    "start": global_start,
                    "end": global_end,
                    "text": seg['text'].strip(),
                    "chunk": res['chunk_index']
                })
        
        # Sort by start time
        all_segments.sort(key=lambda x: x['start'])
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            for seg in all_segments:
                time_str = f"[{TextMerger.format_timestamp(seg['start'])} --> {TextMerger.format_timestamp(seg['end'])}]"
                f.write(f"{time_str} {seg['text']}\n")
                
        return output_path

    @staticmethod
    def format_timestamp(seconds):
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds - int(seconds)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
