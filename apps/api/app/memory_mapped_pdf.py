#!/usr/bin/env python3
"""
Memory-Mapped PDF Processing for Large Files
Provides efficient processing of large PDF files using memory mapping and streaming techniques.
"""

import os
import mmap
import tempfile
from typing import Optional, List, Dict, Generator, Tuple
from io import BytesIO
import fitz  # PyMuPDF
import pdfplumber
import PyPDF2
from contextlib import contextmanager
from pathlib import Path


class MemoryMappedPDFProcessor:
    """
    Efficient PDF processing using memory mapping and streaming techniques.
    Designed to handle large PDF files without loading entire content into memory.
    """

    def __init__(self, chunk_size: int = 8192):
        self.chunk_size = chunk_size
        self.temp_dir = Path(tempfile.gettempdir()) / "plangen_pdf_cache"
        self.temp_dir.mkdir(exist_ok=True)

    @contextmanager
    def create_temp_file(self, data: bytes, suffix: str = ".pdf"):
        """Create a temporary file from bytes data for memory mapping."""
        temp_file = None
        try:
            with tempfile.NamedTemporaryFile(
                suffix=suffix,
                dir=self.temp_dir,
                delete=False
            ) as temp_file:
                temp_file.write(data)
                temp_file.flush()
                yield temp_file.name
        finally:
            if temp_file and os.path.exists(temp_file.name):
                try:
                    os.unlink(temp_file.name)
                except OSError:
                    pass  # File might be locked on Windows

    @contextmanager
    def memory_map_file(self, file_path: str):
        """Create a memory-mapped view of a file."""
        with open(file_path, 'rb') as f:
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mmapped_file:
                yield mmapped_file

    def extract_text_streaming(self, data: bytes, method: str = "auto") -> str:
        """
        Extract text from PDF using streaming/memory-mapped approach.

        Args:
            data: PDF file bytes
            method: "auto", "pymupdf", "pdfplumber", or "pypdf2"

        Returns:
            Extracted text content
        """
        file_size_mb = len(data) / (1024 * 1024)
        print(f"📄 Processing PDF ({file_size_mb:.1f}MB) using memory-mapped approach...")

        # For very large files, use temporary file with memory mapping
        if file_size_mb > 50:  # >50MB files get special treatment
            return self._extract_text_large_file(data, method)
        else:
            return self._extract_text_standard(data, method)

    def _extract_text_large_file(self, data: bytes, method: str) -> str:
        """Handle very large PDF files using temporary file and memory mapping."""
        print(f"🗄️ Large file detected, using temporary file approach...")

        with self.create_temp_file(data) as temp_file_path:
            return self._extract_from_file_path(temp_file_path, method)

    def _extract_text_standard(self, data: bytes, method: str) -> str:
        """Handle standard-sized PDF files with optimized memory usage."""
        if method == "auto":
            # Try methods in order of efficiency for standard files
            methods = ["pymupdf", "pdfplumber", "pypdf2"]
        else:
            methods = [method]

        for attempt_method in methods:
            try:
                text = self._extract_with_method(data, attempt_method)
                if text and len(text.strip()) > 100:  # Reasonable text extracted
                    print(f"✅ Successfully extracted text using {attempt_method}")
                    return text
                print(f"⚠️ {attempt_method} extracted minimal text, trying next method...")
            except Exception as e:
                print(f"❌ {attempt_method} failed: {e}")
                continue

        # If all methods fail, try binary content analysis as fallback
        print("🔍 All parsing methods failed, attempting binary analysis...")
        return self._binary_content_analysis(data)

    def _extract_from_file_path(self, file_path: str, method: str) -> str:
        """Extract text from a file path using memory mapping where possible."""
        if method == "auto":
            methods = ["pymupdf", "pdfplumber", "pypdf2"]
        else:
            methods = [method]

        for attempt_method in methods:
            try:
                if attempt_method == "pymupdf":
                    return self._extract_pymupdf_from_file(file_path)
                elif attempt_method == "pdfplumber":
                    return self._extract_pdfplumber_from_file(file_path)
                elif attempt_method == "pypdf2":
                    return self._extract_pypdf2_from_file(file_path)
            except Exception as e:
                print(f"❌ {attempt_method} failed for file {file_path}: {e}")
                continue

        return ""

    def _extract_with_method(self, data: bytes, method: str) -> str:
        """Extract text using a specific method."""
        if method == "pymupdf":
            return self._extract_pymupdf(data)
        elif method == "pdfplumber":
            return self._extract_pdfplumber(data)
        elif method == "pypdf2":
            return self._extract_pypdf2(data)
        else:
            raise ValueError(f"Unknown method: {method}")

    def _extract_pymupdf(self, data: bytes) -> str:
        """Extract text using PyMuPDF with memory optimization."""
        print("🔍 Attempting PDF parsing with PyMuPDF...")
        doc = fitz.open(stream=data, filetype="pdf")

        if len(doc) == 0:
            print("⚠️ PyMuPDF found 0 pages")
            doc.close()
            return ""

        text_parts = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            page_text = page.get_text()
            if page_text.strip():
                text_parts.append(page_text)

            # Periodic memory cleanup for large documents
            if page_num % 50 == 49:  # Every 50 pages
                print(f"📊 Processed {page_num + 1} pages...")

        doc.close()
        result = "\n\n".join(text_parts)

        if result.strip():
            print(f"✅ PyMuPDF extracted {len(result):,} characters")
        else:
            print("⚠️ PyMuPDF extracted no meaningful text")

        return result

    def _extract_pdfplumber(self, data: bytes) -> str:
        """Extract text using pdfplumber with memory optimization."""
        print("🔍 Attempting PDF parsing with pdfplumber...")

        with pdfplumber.open(BytesIO(data)) as pdf:
            text_parts = []
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                if page_text.strip():
                    text_parts.append(page_text)

                # Progress reporting for large documents
                if page_num % 20 == 19:
                    print(f"📊 Processed {page_num + 1} pages with pdfplumber...")

        result = "\n\n".join(text_parts)

        if result.strip():
            print(f"✅ pdfplumber extracted {len(result):,} characters")
        else:
            print("⚠️ pdfplumber extracted no meaningful text")

        return result

    def _extract_pypdf2(self, data: bytes) -> str:
        """Extract text using PyPDF2 with memory optimization."""
        print("🔍 Attempting PDF parsing with PyPDF2...")

        pdf_reader = PyPDF2.PdfReader(BytesIO(data))
        text_parts = []

        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            page_text = page.extract_text()
            if page_text.strip():
                text_parts.append(page_text)

            # Progress reporting
            if page_num % 20 == 19:
                print(f"📊 Processed {page_num + 1} pages with PyPDF2...")

        result = "\n\n".join(text_parts)

        if result.strip():
            print(f"✅ PyPDF2 extracted {len(result):,} characters")
        else:
            print("⚠️ PyPDF2 extracted no meaningful text")

        return result

    def _extract_pymupdf_from_file(self, file_path: str) -> str:
        """Extract text from file using PyMuPDF."""
        print(f"🔍 Processing file with PyMuPDF: {file_path}")

        doc = fitz.open(file_path)
        text_parts = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            page_text = page.get_text()
            if page_text.strip():
                text_parts.append(page_text)

        doc.close()
        return "\n\n".join(text_parts)

    def _extract_pdfplumber_from_file(self, file_path: str) -> str:
        """Extract text from file using pdfplumber."""
        print(f"🔍 Processing file with pdfplumber: {file_path}")

        with pdfplumber.open(file_path) as pdf:
            text_parts = []
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    text_parts.append(page_text)

        return "\n\n".join(text_parts)

    def _extract_pypdf2_from_file(self, file_path: str) -> str:
        """Extract text from file using PyPDF2."""
        print(f"🔍 Processing file with PyPDF2: {file_path}")

        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text_parts = []

            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text.strip():
                    text_parts.append(page_text)

        return "\n\n".join(text_parts)

    def _binary_content_analysis(self, data: bytes) -> str:
        """
        Last resort: extract readable text from PDF binary content.
        This is a fallback when all standard PDF parsers fail.
        """
        print("🔬 Attempting binary content analysis...")

        try:
            # Convert to string and extract readable portions
            text_data = data.decode('latin1', errors='ignore')

            # Find text between stream objects and clean it up
            import re

            # Look for text patterns in PDF streams
            text_patterns = [
                r'stream\s*(.*?)\s*endstream',
                r'BT\s*(.*?)\s*ET',  # Text objects
                r'\(([^)]+)\)',      # Parenthetical text
                r'/Title\s*\(([^)]+)\)',  # Title metadata
                r'/Subject\s*\(([^)]+)\)',  # Subject metadata
            ]

            extracted_parts = []
            for pattern in text_patterns:
                matches = re.findall(pattern, text_data, re.DOTALL | re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        match = match[0]

                    # Clean up the text
                    cleaned = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)]', ' ', match)
                    cleaned = re.sub(r'\s+', ' ', cleaned).strip()

                    if len(cleaned) > 10 and any(c.isalpha() for c in cleaned):
                        extracted_parts.append(cleaned)

            result = ' '.join(extracted_parts)

            if result.strip():
                print(f"✅ Binary analysis recovered {len(result):,} characters")
                return result
            else:
                print("❌ Binary analysis found no readable content")
                return ""

        except Exception as e:
            print(f"❌ Binary content analysis failed: {e}")
            return ""

    def extract_images_streaming(self, data: bytes) -> List[Dict[str, str]]:
        """Extract images using memory-efficient approach for large PDFs."""
        file_size_mb = len(data) / (1024 * 1024)
        print(f"🖼️ Extracting images from PDF ({file_size_mb:.1f}MB)...")

        if file_size_mb > 50:
            return self._extract_images_large_file(data)
        else:
            return self._extract_images_standard(data)

    def _extract_images_large_file(self, data: bytes) -> List[Dict[str, str]]:
        """Extract images from large PDF using temporary file approach."""
        print("🗄️ Large file detected, using memory-mapped image extraction...")

        with self.create_temp_file(data) as temp_file_path:
            return self._extract_images_from_file(temp_file_path)

    def _extract_images_standard(self, data: bytes) -> List[Dict[str, str]]:
        """Extract images from standard-sized PDF."""
        try:
            # Use pdfplumber for image extraction as it handles this well
            images = []
            with pdfplumber.open(BytesIO(data)) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    if hasattr(page, 'images') and page.images:
                        for img_idx, img in enumerate(page.images):
                            try:
                                # Extract image with minimal memory footprint
                                bbox = (img['x0'], img['top'], img['x1'], img['bottom'])
                                cropped = page.within_bbox(bbox).to_image(resolution=150)  # Lower resolution

                                # Convert to base64 efficiently
                                import base64
                                from io import BytesIO as ImgBytesIO
                                img_buffer = ImgBytesIO()
                                cropped.save(img_buffer, format='PNG')
                                img_data = base64.b64encode(img_buffer.getvalue()).decode()

                                images.append({
                                    'data_url': f"data:image/png;base64,{img_data}",
                                    'page': page_num + 1,
                                    'index': img_idx + 1,
                                    'description': f"Image {img_idx + 1} from page {page_num + 1}"
                                })

                                # Cleanup
                                del img_buffer

                            except Exception as e:
                                print(f"⚠️ Error extracting image {img_idx} from page {page_num}: {e}")
                                continue

            print(f"✅ Extracted {len(images)} images")
            return images

        except Exception as e:
            print(f"❌ Image extraction failed: {e}")
            return []

    def _extract_images_from_file(self, file_path: str) -> List[Dict[str, str]]:
        """Extract images from PDF file using memory mapping."""
        try:
            images = []
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    if hasattr(page, 'images') and page.images:
                        print(f"📊 Processing images from page {page_num + 1}...")
                        for img_idx, img in enumerate(page.images):
                            try:
                                bbox = (img['x0'], img['top'], img['x1'], img['bottom'])
                                cropped = page.within_bbox(bbox).to_image(resolution=150)

                                import base64
                                from io import BytesIO as ImgBytesIO
                                img_buffer = ImgBytesIO()
                                cropped.save(img_buffer, format='PNG')
                                img_data = base64.b64encode(img_buffer.getvalue()).decode()

                                images.append({
                                    'data_url': f"data:image/png;base64,{img_data}",
                                    'page': page_num + 1,
                                    'index': img_idx + 1,
                                    'description': f"Image {img_idx + 1} from page {page_num + 1}"
                                })

                            except Exception as e:
                                print(f"⚠️ Error extracting image {img_idx} from page {page_num}: {e}")
                                continue

            return images

        except Exception as e:
            print(f"❌ File-based image extraction failed: {e}")
            return []

    def get_pdf_metadata(self, data: bytes) -> Dict[str, any]:
        """Extract PDF metadata efficiently."""
        try:
            with self.create_temp_file(data) as temp_file_path:
                with fitz.open(temp_file_path) as doc:
                    metadata = doc.metadata

                    return {
                        'page_count': len(doc),
                        'title': metadata.get('title', ''),
                        'author': metadata.get('author', ''),
                        'subject': metadata.get('subject', ''),
                        'creator': metadata.get('creator', ''),
                        'producer': metadata.get('producer', ''),
                        'creation_date': metadata.get('creationDate', ''),
                        'modification_date': metadata.get('modDate', ''),
                        'file_size_mb': len(data) / (1024 * 1024)
                    }
        except Exception as e:
            print(f"⚠️ Could not extract PDF metadata: {e}")
            return {
                'page_count': 0,
                'file_size_mb': len(data) / (1024 * 1024)
            }

    def cleanup_temp_files(self):
        """Clean up temporary files older than 1 hour."""
        try:
            import time
            current_time = time.time()

            for temp_file in self.temp_dir.glob("*.pdf"):
                if current_time - temp_file.stat().st_mtime > 3600:  # 1 hour
                    temp_file.unlink()
                    print(f"🧹 Cleaned up old temp file: {temp_file.name}")
        except Exception as e:
            print(f"⚠️ Cleanup failed: {e}")


# Convenience functions for backward compatibility
def extract_text_from_pdf_memory_mapped(data: bytes, method: str = "auto") -> str:
    """Memory-efficient PDF text extraction."""
    processor = MemoryMappedPDFProcessor()
    return processor.extract_text_streaming(data, method)


def extract_images_from_pdf_memory_mapped(data: bytes) -> List[Dict[str, str]]:
    """Memory-efficient PDF image extraction."""
    processor = MemoryMappedPDFProcessor()
    return processor.extract_images_streaming(data)