import re
from typing import List, Dict, Tuple
import math

class DocumentChunker:
    """Smart document chunking service for large documents."""
    
    def __init__(self, 
                 max_chunk_chars: int = 15000, 
                 overlap_chars: int = 1000,
                 min_chunk_chars: int = 2000):
        self.max_chunk_chars = max_chunk_chars
        self.overlap_chars = overlap_chars  
        self.min_chunk_chars = min_chunk_chars
    
    def chunk_document(self, text: str, chunk_size: int = None, overlap: int = None, preserve_structure: bool = True) -> List[Dict]:
        """
        Split document into intelligent chunks that respect content structure.

        Args:
            text: The document text to chunk
            chunk_size: Override default max chunk size
            overlap: Override default overlap size
            preserve_structure: Whether to preserve document structure

        Returns:
            List of chunk dicts with 'text', 'start_char', 'end_char', 'section_type'
        """
        # Use overrides if provided
        if chunk_size:
            self.max_chunk_chars = chunk_size
        if overlap:
            self.overlap_chars = overlap
        if len(text) <= self.max_chunk_chars:
            return [self._create_chunk(text, 0, len(text), "single")]
        
        if preserve_structure:
            return self._chunk_by_structure(text)
        else:
            return self._chunk_by_size(text)
    
    def _chunk_by_structure(self, text: str) -> List[Dict]:
        """Intelligent chunking that preserves document structure."""
        chunks = []
        
        # Try to split by major sections first
        sections = self._identify_sections(text)
        
        current_chunk = ""
        current_start = 0
        
        for section in sections:
            section_text = section['text']
            
            # If current chunk + new section exceeds limit, save current chunk
            if (len(current_chunk) + len(section_text) > self.max_chunk_chars and 
                len(current_chunk) >= self.min_chunk_chars):
                
                chunks.append(self._create_chunk(
                    current_chunk, 
                    current_start, 
                    current_start + len(current_chunk),
                    "structural"
                ))
                
                # Start new chunk with overlap from previous
                overlap_text = self._get_overlap_text(current_chunk, self.overlap_chars)
                current_chunk = overlap_text + section_text
                current_start = section['start'] - len(overlap_text)
            else:
                # Add section to current chunk
                if not current_chunk:
                    current_start = section['start']
                current_chunk += section_text
        
        # Add final chunk
        if current_chunk:
            chunks.append(self._create_chunk(
                current_chunk, 
                current_start, 
                current_start + len(current_chunk),
                "structural"
            ))
        
        # If structural chunking failed, fall back to size-based
        if not chunks:
            chunks = self._chunk_by_size(text)
        
        return chunks
    
    def _chunk_by_size(self, text: str) -> List[Dict]:
        """Simple size-based chunking with smart break points."""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.max_chunk_chars
            
            if end >= len(text):
                # Last chunk
                chunk_text = text[start:]
                chunks.append(self._create_chunk(chunk_text, start, len(text), "sized"))
                break
            
            # Find good break point (sentence, paragraph, or word boundary)
            break_point = self._find_break_point(text, start, end)
            
            chunk_text = text[start:break_point]
            chunks.append(self._create_chunk(chunk_text, start, break_point, "sized"))
            
            # Move start back by overlap amount
            start = break_point - self.overlap_chars
            if start < 0:
                start = break_point
        
        return chunks
    
    def _identify_sections(self, text: str) -> List[Dict]:
        """Identify document sections based on headers, topics, etc."""
        sections = []
        
        # Look for various section markers
        section_patterns = [
            r'^#{1,6}\s+(.+)$',  # Markdown headers
            r'^(\d+\.?\d*\.?\s+.+)$',  # Numbered sections
            r'^([A-Z][A-Z\s]+)$',  # ALL CAPS headers
            r'^(.+):$',  # Colon-terminated headers
            r'^\s*([A-Z][^.!?]*[.!?])\s*$'  # Standalone sentences (potential topics)
        ]
        
        lines = text.split('\n')
        current_section = ""
        section_start = 0
        last_end = 0
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            
            # Check if line matches any section pattern
            is_section_break = False
            for pattern in section_patterns:
                if re.match(pattern, line_stripped):
                    is_section_break = True
                    break
            
            # Also break on double newlines (paragraph breaks)
            if not line_stripped and current_section.strip():
                is_section_break = True
            
            if is_section_break and current_section.strip():
                # Save previous section
                sections.append({
                    'text': current_section,
                    'start': section_start,
                    'end': last_end,
                    'type': 'content'
                })
                current_section = line + '\n'
                section_start = last_end
            else:
                current_section += line + '\n'
            
            last_end += len(line) + 1  # +1 for newline
        
        # Add final section
        if current_section.strip():
            sections.append({
                'text': current_section,
                'start': section_start,
                'end': len(text),
                'type': 'content'
            })
        
        return sections
    
    def _find_break_point(self, text: str, start: int, preferred_end: int) -> int:
        """Find the best break point near preferred_end."""
        # Look for sentence endings within last 500 chars
        search_start = max(start, preferred_end - 500)
        search_text = text[search_start:preferred_end]
        
        # Find sentence endings (. ! ?)
        sentence_ends = []
        for match in re.finditer(r'[.!?]\s+', search_text):
            sentence_ends.append(search_start + match.end())
        
        if sentence_ends:
            return sentence_ends[-1]
        
        # Look for paragraph breaks
        paragraph_breaks = []
        for match in re.finditer(r'\n\n', search_text):
            paragraph_breaks.append(search_start + match.end())
        
        if paragraph_breaks:
            return paragraph_breaks[-1]
        
        # Look for word boundaries
        word_boundaries = []
        for match in re.finditer(r'\s+', text[preferred_end-200:preferred_end]):
            word_boundaries.append(preferred_end - 200 + match.end())
        
        if word_boundaries:
            return word_boundaries[-1]
        
        # Fall back to preferred end
        return preferred_end
    
    def _get_overlap_text(self, text: str, overlap_size: int) -> str:
        """Get overlap text from end of previous chunk."""
        if len(text) <= overlap_size:
            return text
        
        # Try to get complete sentences for overlap
        overlap_text = text[-overlap_size:]
        
        # Find first complete sentence in overlap
        sentence_match = re.search(r'[.!?]\s+', overlap_text)
        if sentence_match:
            return overlap_text[sentence_match.end():]
        
        return overlap_text
    
    def _create_chunk(self, text: str, start: int, end: int, chunk_type: str) -> Dict:
        """Create a chunk dictionary with metadata."""
        return {
            'text': text.strip(),
            'start_char': start,
            'end_char': end,
            'section_type': chunk_type,
            'length': len(text.strip()),
            'word_count': len(text.strip().split())
        }
    
    def estimate_processing_time(self, chunks: List[Dict], base_time_per_chunk: float = 30.0) -> float:
        """Estimate processing time for all chunks in seconds."""
        total_time = 0
        for chunk in chunks:
            # Adjust time based on chunk size
            size_multiplier = min(2.0, chunk['length'] / 10000)
            total_time += base_time_per_chunk * size_multiplier
        
        return total_time
    
    def get_chunk_summary(self, chunks: List[Dict]) -> Dict:
        """Get summary statistics about the chunks."""
        if not chunks:
            return {}
        
        total_chars = sum(chunk['length'] for chunk in chunks)
        total_words = sum(chunk['word_count'] for chunk in chunks)
        
        return {
            'total_chunks': len(chunks),
            'total_characters': total_chars,
            'total_words': total_words,
            'avg_chunk_size': total_chars / len(chunks),
            'estimated_processing_time_minutes': self.estimate_processing_time(chunks) / 60,
            'chunk_types': list(set(chunk['section_type'] for chunk in chunks))
        }