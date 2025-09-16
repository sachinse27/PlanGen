"""
Multi-Source Content Processor for MCAT Flashcard Generation
Handles multiple files, URLs, and verifies MCAT relevance
"""

import re
import json
import requests
from typing import List, Dict, Optional, Tuple
from urllib.parse import urlparse
import PyPDF2
from bs4 import BeautifulSoup
from io import BytesIO
import hashlib
from datetime import datetime

class MultiSourceProcessor:
    """Processes multiple content sources for MCAT flashcard generation"""
    
    # MCAT topic keywords for relevance verification
    MCAT_TOPICS = {
        'biology': [
            'cell', 'membrane', 'organelle', 'mitochondria', 'nucleus', 'DNA', 'RNA',
            'protein', 'enzyme', 'metabolism', 'respiration', 'photosynthesis',
            'gene', 'chromosome', 'mutation', 'evolution', 'ecology', 'neuron',
            'hormone', 'endocrine', 'immune', 'antibody', 'pathogen', 'virus',
            'bacteria', 'reproduction', 'meiosis', 'mitosis', 'inheritance'
        ],
        'chemistry': [
            'atom', 'molecule', 'bond', 'ionic', 'covalent', 'electron', 'proton',
            'neutron', 'periodic', 'element', 'compound', 'reaction', 'equilibrium',
            'acid', 'base', 'pH', 'buffer', 'oxidation', 'reduction', 'redox',
            'thermodynamics', 'kinetics', 'enthalpy', 'entropy', 'gibbs', 'organic',
            'hydrocarbon', 'functional group', 'alkane', 'alkene', 'aromatic'
        ],
        'physics': [
            'force', 'mass', 'acceleration', 'velocity', 'momentum', 'energy',
            'work', 'power', 'pressure', 'temperature', 'heat', 'thermodynamics',
            'wave', 'frequency', 'wavelength', 'amplitude', 'light', 'optics',
            'lens', 'mirror', 'electric', 'magnetic', 'field', 'charge', 'current',
            'voltage', 'resistance', 'circuit', 'capacitor', 'inductor'
        ],
        'psychology': [
            'behavior', 'cognition', 'memory', 'learning', 'conditioning',
            'classical', 'operant', 'reinforcement', 'punishment', 'motivation',
            'emotion', 'personality', 'development', 'piaget', 'erikson',
            'freud', 'social', 'conformity', 'obedience', 'perception',
            'sensation', 'consciousness', 'sleep', 'dream', 'disorder'
        ],
        'sociology': [
            'society', 'culture', 'socialization', 'norm', 'value', 'belief',
            'role', 'status', 'group', 'institution', 'stratification', 'class',
            'inequality', 'discrimination', 'prejudice', 'stereotype', 'identity',
            'demographic', 'urbanization', 'globalization', 'social movement'
        ],
        'biochemistry': [
            'amino acid', 'peptide', 'polypeptide', 'primary structure',
            'secondary structure', 'tertiary structure', 'quaternary',
            'carbohydrate', 'monosaccharide', 'disaccharide', 'polysaccharide',
            'lipid', 'fatty acid', 'triglyceride', 'phospholipid', 'steroid',
            'nucleotide', 'nucleoside', 'purine', 'pyrimidine', 'glycolysis',
            'krebs cycle', 'citric acid cycle', 'electron transport chain'
        ]
    }
    
    # Trusted MCAT resource domains
    TRUSTED_MCAT_DOMAINS = [
        'aamc.org',
        'khanacademy.org',
        'mcat-prep.com',
        'ncbi.nlm.nih.gov',
        'pubmed.ncbi.nlm.nih.gov',
        'nature.com',
        'sciencedirect.com',
        'coursera.org',
        'edx.org',
        'wikipedia.org',  # For general reference
        'jackwestin.com',
        'premedhq.com',
        'mcat.me',
        'reddit.com/r/mcat',
        'studentdoctor.net'
    ]
    
    def __init__(self, llm_service=None):
        self.llm = llm_service
        self.processed_sources = []
        self.combined_content = {}
        
    def verify_mcat_relevance(self, content: str, source_name: str = "") -> Tuple[bool, float, str]:
        """
        Verify if content is MCAT-relevant
        Returns: (is_relevant, confidence_score, detected_subject)
        """
        content_lower = content.lower()
        
        # Count keyword matches per subject
        subject_scores = {}
        for subject, keywords in self.MCAT_TOPICS.items():
            matches = sum(1 for keyword in keywords if keyword in content_lower)
            subject_scores[subject] = matches
        
        # Get top subject
        max_subject = max(subject_scores, key=subject_scores.get)
        max_score = subject_scores[max_subject]
        
        # Calculate confidence (percentage of keywords found)
        total_keywords = len(self.MCAT_TOPICS[max_subject])
        confidence = min(max_score / total_keywords, 1.0)
        
        # Consider relevant if at least 5% of keywords match
        is_relevant = confidence >= 0.05
        
        # Additional check: look for explicit MCAT mentions
        if 'mcat' in content_lower or 'medical college admission test' in content_lower:
            is_relevant = True
            confidence = max(confidence, 0.8)
        
        return is_relevant, confidence, max_subject
    
    def fetch_url_content(self, url: str) -> Optional[Dict]:
        """Fetch and extract content from a URL"""
        try:
            # Check if URL is from trusted domain
            domain = urlparse(url).netloc.lower()
            is_trusted = any(trusted in domain for trusted in self.TRUSTED_MCAT_DOMAINS)
            
            # Fetch the content
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Parse HTML content
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Extract title
            title = soup.find('title')
            title_text = title.string if title else url
            
            # Extract images if any
            images = []
            for img in soup.find_all('img', src=True):
                img_url = img['src']
                if not img_url.startswith('http'):
                    img_url = requests.compat.urljoin(url, img_url)
                images.append({
                    'url': img_url,
                    'alt': img.get('alt', ''),
                    'description': img.get('title', img.get('alt', ''))
                })
            
            return {
                'url': url,
                'title': title_text,
                'content': text,
                'images': images,
                'is_trusted': is_trusted,
                'domain': domain,
                'fetched_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error fetching URL {url}: {e}")
            return None
    
    def process_pdf_file(self, file_content: bytes, filename: str) -> Optional[Dict]:
        """Process PDF file content with memory optimization for large files"""
        try:
            file_size_mb = len(file_content) / (1024 * 1024)

            # Use memory-mapped processing for large files (>10MB)
            if file_size_mb > 10:
                print(f"📄 Large PDF detected ({file_size_mb:.1f}MB), using memory-mapped processing...")
                from .memory_mapped_pdf import MemoryMappedPDFProcessor

                processor = MemoryMappedPDFProcessor()
                text = processor.extract_text_streaming(file_content, method="auto")
                metadata = processor.get_pdf_metadata(file_content)

                return {
                    'filename': filename,
                    'content': text,
                    'type': 'pdf',
                    'page_count': metadata.get('page_count', 0),
                    'file_size_mb': file_size_mb,
                    'processing_method': 'memory_mapped'
                }
            else:
                # Use standard PyPDF2 for smaller files
                pdf_reader = PyPDF2.PdfReader(BytesIO(file_content))
                text = ""
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text()

                return {
                    'filename': filename,
                    'content': text,
                    'type': 'pdf',
                    'page_count': len(pdf_reader.pages),
                    'file_size_mb': file_size_mb,
                    'processing_method': 'standard'
                }

        except Exception as e:
            print(f"Error processing PDF {filename}: {e}")
            return None
    
    def process_text_file(self, content: str, filename: str) -> Dict:
        """Process plain text content"""
        return {
            'filename': filename,
            'content': content,
            'type': 'text'
        }
    
    def combine_sources(self, sources: List[Dict]) -> Dict:
        """
        Combine multiple sources into organized content
        Groups by subject and maintains source attribution
        """
        combined = {
            'total_sources': len(sources),
            'subjects': {},
            'all_content': "",
            'source_map': [],
            'images': []
        }
        
        for idx, source in enumerate(sources):
            content = source.get('content', '')
            
            # Verify MCAT relevance
            is_relevant, confidence, subject = self.verify_mcat_relevance(content)
            
            if not is_relevant:
                print(f"⚠️ Source {source.get('filename', source.get('url', 'Unknown'))} "
                      f"appears not MCAT-relevant (confidence: {confidence:.2%})")
                continue
            
            # Add to subject-specific content
            if subject not in combined['subjects']:
                combined['subjects'][subject] = {
                    'content': [],
                    'sources': []
                }
            
            combined['subjects'][subject]['content'].append(content)
            combined['subjects'][subject]['sources'].append({
                'index': idx,
                'name': source.get('filename', source.get('url', 'Unknown')),
                'confidence': confidence
            })
            
            # Add to all content
            combined['all_content'] += f"\n\n--- Source: {source.get('filename', source.get('url', ''))} ---\n"
            combined['all_content'] += content
            
            # Track source mapping
            combined['source_map'].append({
                'index': idx,
                'name': source.get('filename', source.get('url', 'Unknown')),
                'subject': subject,
                'confidence': confidence,
                'content_hash': hashlib.md5(content.encode()).hexdigest()
            })
            
            # Collect images if any
            if 'images' in source:
                for img in source['images']:
                    img['source_index'] = idx
                    combined['images'].append(img)
        
        return combined
    
    def process_multiple_sources(self, 
                                files: List[Dict] = None, 
                                urls: List[str] = None,
                                text_inputs: List[Dict] = None) -> Dict:
        """
        Main method to process multiple sources
        files: List of {'filename': str, 'content': bytes/str}
        urls: List of URL strings
        text_inputs: List of {'title': str, 'content': str}
        """
        all_sources = []
        
        # Process files
        if files:
            for file_data in files:
                filename = file_data['filename']
                content = file_data['content']
                
                if filename.endswith('.pdf'):
                    processed = self.process_pdf_file(content, filename)
                else:
                    # Assume text file
                    if isinstance(content, bytes):
                        content = content.decode('utf-8', errors='ignore')
                    processed = self.process_text_file(content, filename)
                
                if processed:
                    all_sources.append(processed)
        
        # Process URLs
        if urls:
            for url in urls:
                url_content = self.fetch_url_content(url)
                if url_content:
                    all_sources.append(url_content)
        
        # Process direct text inputs
        if text_inputs:
            for text_input in text_inputs:
                processed = self.process_text_file(
                    text_input['content'],
                    text_input.get('title', 'Direct Input')
                )
                all_sources.append(processed)
        
        # Combine all sources
        combined = self.combine_sources(all_sources)
        
        # Generate summary
        combined['summary'] = self._generate_content_summary(combined)
        
        return combined
    
    def _generate_content_summary(self, combined: Dict) -> Dict:
        """Generate a summary of the combined content"""
        summary = {
            'total_sources': combined['total_sources'],
            'relevant_sources': len(combined['source_map']),
            'subjects_covered': list(combined['subjects'].keys()),
            'total_images': len(combined['images']),
            'content_length': len(combined['all_content']),
            'high_confidence_sources': []
        }
        
        # Find high confidence sources (>70%)
        for source in combined['source_map']:
            if source['confidence'] > 0.7:
                summary['high_confidence_sources'].append({
                    'name': source['name'],
                    'subject': source['subject'],
                    'confidence': f"{source['confidence']:.1%}"
                })
        
        return summary
    
    def suggest_study_order(self, combined: Dict) -> List[str]:
        """
        Suggest optimal order for studying the combined content
        Based on MCAT test structure and prerequisites
        """
        # MCAT logical study order
        subject_order = [
            'chemistry',      # Foundation
            'physics',        # Foundation
            'biochemistry',   # Builds on chemistry
            'biology',        # Builds on biochemistry
            'psychology',     # Behavioral sciences
            'sociology'       # Behavioral sciences
        ]
        
        suggested_order = []
        for subject in subject_order:
            if subject in combined['subjects']:
                source_count = len(combined['subjects'][subject]['sources'])
                suggested_order.append({
                    'subject': subject,
                    'source_count': source_count,
                    'reason': self._get_study_reason(subject)
                })
        
        return suggested_order
    
    def _get_study_reason(self, subject: str) -> str:
        """Get study reason for a subject"""
        reasons = {
            'chemistry': 'Foundation for biochemistry and organic chemistry',
            'physics': 'Foundation for biological systems mechanics',
            'biochemistry': 'Critical for biological processes understanding',
            'biology': 'Core content for medical knowledge',
            'psychology': 'Behavioral component of MCAT',
            'sociology': 'Social determinants of health'
        }
        return reasons.get(subject, 'Important MCAT topic')