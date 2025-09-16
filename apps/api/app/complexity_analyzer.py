import re
import io
from typing import Dict, Any
import PyPDF2
from docx import Document
from .parsers import extract_content_with_metadata


class FileComplexityAnalyzer:
    """Analyzes file complexity to provide accurate time estimation."""
    
    def analyze_file(self, file_data: bytes, filename: str, card_count: int) -> Dict[str, Any]:
        """
        Analyze file complexity and estimate processing time.
        
        Args:
            file_data: Raw file bytes
            filename: Original filename
            card_count: Number of cards to generate
            
        Returns:
            Dict with complexity analysis and time estimate
        """
        complexity_score = 0
        analysis = {
            'file_size_mb': len(file_data) / (1024 * 1024),
            'estimated_minutes': 0,
            'complexity_factors': [],
            'processing_stages': []
        }
        
        # Base processing time
        base_time = max(1.5, card_count * 0.3)  # Minimum 1.5 min, 0.3 min per card
        complexity_score += base_time
        
        # File size factor
        size_mb = analysis['file_size_mb']
        if size_mb > 5:
            size_penalty = (size_mb - 5) * 0.8  # 0.8 min per MB over 5MB
            complexity_score += size_penalty
            analysis['complexity_factors'].append(f"Large file ({size_mb:.1f}MB): +{size_penalty:.1f} min")
        
        # Content complexity analysis
        try:
            content_analysis = self._analyze_content_complexity(file_data, filename)
            complexity_score += content_analysis['time_penalty']
            analysis['complexity_factors'].extend(content_analysis['factors'])
        except Exception as e:
            # Fallback for content analysis errors
            complexity_score += 2.0
            analysis['complexity_factors'].append("Content analysis failed: +2.0 min buffer")
        
        # Format complexity
        format_penalty = self._get_format_complexity(filename)
        if format_penalty > 0:
            complexity_score += format_penalty
            analysis['complexity_factors'].append(f"Complex format: +{format_penalty:.1f} min")
        
        # Cap maximum time at 20 minutes
        final_estimate = min(complexity_score, 20)
        analysis['estimated_minutes'] = round(final_estimate, 1)
        
        # Generate processing stages with time estimates
        analysis['processing_stages'] = self._generate_processing_stages(final_estimate, card_count)
        
        return analysis
    
    def _analyze_content_complexity(self, file_data: bytes, filename: str) -> Dict[str, Any]:
        """Analyze content complexity by extracting and examining the text."""
        try:
            # Extract content preview (first 10% of file for analysis)
            preview_data = file_data[:len(file_data) // 10] if len(file_data) > 10000 else file_data
            extracted = extract_content_with_metadata(preview_data, filename, self._get_content_type(filename))
            
            text = extracted.get('text', '')[:5000]  # Analyze first 5000 chars
            images = extracted.get('images', [])
            
            time_penalty = 0
            factors = []
            
            # Image complexity
            image_count = len(images)
            if image_count > 0:
                image_penalty = min(image_count * 0.3, 3.0)  # Max 3 min for images
                time_penalty += image_penalty
                factors.append(f"{image_count} images: +{image_penalty:.1f} min")
            
            # Text complexity indicators
            if text:
                # Scientific/technical content
                technical_patterns = [
                    r'\b(?:equation|formula|theorem|hypothesis|methodology)\b',
                    r'\b(?:DNA|RNA|protein|molecule|enzyme)\b',
                    r'\b(?:algorithm|function|variable|parameter)\b',
                    r'[A-Z]{2,}\d+|[a-z]+\d+[a-z]*',  # Technical codes
                    r'\$[^$]+\$|\\\([^)]+\\\)',  # Math expressions
                ]
                
                technical_matches = sum(len(re.findall(pattern, text, re.IGNORECASE)) 
                                      for pattern in technical_patterns)
                
                if technical_matches > 20:
                    tech_penalty = min(technical_matches * 0.05, 2.0)  # Max 2 min
                    time_penalty += tech_penalty
                    factors.append(f"Technical content: +{tech_penalty:.1f} min")
                
                # Table/structured data
                table_indicators = len(re.findall(r'\t|\|.*\|', text))
                if table_indicators > 10:
                    table_penalty = min(table_indicators * 0.02, 1.5)  # Max 1.5 min
                    time_penalty += table_penalty
                    factors.append(f"Tables/structured data: +{table_penalty:.1f} min")
                
                # Dense content (long paragraphs, complex sentences)
                sentences = re.split(r'[.!?]+', text)
                long_sentences = sum(1 for s in sentences if len(s.strip()) > 100)
                if long_sentences > len(sentences) * 0.3:  # >30% long sentences
                    dense_penalty = 1.0
                    time_penalty += dense_penalty
                    factors.append(f"Dense/complex text: +{dense_penalty:.1f} min")
            
            return {'time_penalty': time_penalty, 'factors': factors}
            
        except Exception:
            return {'time_penalty': 1.0, 'factors': ['Content analysis error: +1.0 min']}
    
    def _get_format_complexity(self, filename: str) -> float:
        """Return complexity penalty based on file format."""
        ext = filename.lower().split('.')[-1] if '.' in filename else ''
        
        complexity_map = {
            'pdf': 1.5,  # PDFs require more processing
            'docx': 1.0,  # DOCX has decent extraction
            'doc': 2.0,   # Older format, harder to parse
            'pptx': 1.5,  # Presentations can be complex
            'txt': 0.0,   # Plain text is easy
            'md': 0.2,    # Markdown is simple
        }
        
        return complexity_map.get(ext, 1.0)  # Default penalty for unknown formats
    
    def _get_content_type(self, filename: str) -> str:
        """Get content type from filename."""
        ext = filename.lower().split('.')[-1] if '.' in filename else ''
        
        type_map = {
            'pdf': 'application/pdf',
            'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'doc': 'application/msword',
            'txt': 'text/plain',
            'md': 'text/markdown',
        }
        
        return type_map.get(ext, 'application/octet-stream')
    
    def _generate_processing_stages(self, total_time: float, card_count: int) -> list:
        """Generate processing stages with time estimates."""
        stages = []
        
        # Distribute time across stages proportionally
        extraction_time = max(0.5, total_time * 0.2)
        analysis_time = max(0.3, total_time * 0.15)
        generation_time = max(1.0, total_time * 0.5)
        enhancement_time = max(0.3, total_time * 0.1)
        packaging_time = max(0.2, total_time * 0.05)
        
        stages = [
            {
                'stage': 'Extracting content from document',
                'estimated_seconds': int(extraction_time * 60),
                'description': 'Reading file, extracting text and images'
            },
            {
                'stage': 'Analyzing content structure',
                'estimated_seconds': int(analysis_time * 60),
                'description': 'Identifying topics and key concepts'
            },
            {
                'stage': f'Generating {card_count} flashcards',
                'estimated_seconds': int(generation_time * 60),
                'description': 'AI creating questions and answers'
            },
            {
                'stage': 'Adding images and references',
                'estimated_seconds': int(enhancement_time * 60),
                'description': 'Enhancing cards with visual content'
            },
            {
                'stage': 'Building Anki package',
                'estimated_seconds': int(packaging_time * 60),
                'description': 'Creating downloadable .apkg file'
            }
        ]
        
        return stages


# Global instance
complexity_analyzer = FileComplexityAnalyzer()