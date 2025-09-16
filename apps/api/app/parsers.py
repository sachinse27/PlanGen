
import io
import re
from typing import Optional, List, Dict, Tuple
import pdfplumber
from docx import Document
import pandas as pd
from PIL import Image
import base64
from .memory_mapped_pdf import MemoryMappedPDFProcessor

def extract_text_from_pdf(data: bytes) -> str:
    """Extract text from PDF with automatic memory optimization for large files."""
    file_size_mb = len(data) / (1024 * 1024)

    # Use memory-mapped processing for large files (>10MB)
    if file_size_mb > 10:
        print(f"📄 Large PDF detected ({file_size_mb:.1f}MB), using memory-mapped processing...")
        processor = MemoryMappedPDFProcessor()
        return processor.extract_text_streaming(data, method="auto")
    else:
        # Use standard approach for smaller files
        text = []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for page in pdf.pages:
                text.append(page.extract_text() or "")
        return "\n\n".join(text)

def extract_text_from_docx(data: bytes) -> str:
    f = io.BytesIO(data)
    doc = Document(f)
    return "\n".join(p.text for p in doc.paragraphs)

def extract_text_from_csv_or_xlsx(data: bytes, filename: str) -> str:
    f = io.BytesIO(data)
    if filename.lower().endswith((".xlsx",".xls")):
        df = pd.read_excel(f)
    else:
        df = pd.read_csv(f)
    df = df.fillna("")
    lines = [" | ".join(str(v) for v in row) for row in df.to_numpy()]
    return "\n".join(lines)

def extract_urls_from_text(text: str) -> List[str]:
    """Extract URLs from text content."""
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+|www\.[^\s<>"{}|\\^`\[\]]+\.[a-z]{2,6}[^\s<>"{}|\\^`\[\]]*'
    urls = re.findall(url_pattern, text, re.IGNORECASE)
    
    # Clean and validate URLs
    valid_urls = []
    for url in urls:
        # Remove trailing punctuation
        url = re.sub(r'[.,;:!?)]+$', '', url)
        # Add http:// to www. URLs
        if url.lower().startswith('www.'):
            url = 'http://' + url
        valid_urls.append(url)
    
    return list(set(valid_urls))  # Remove duplicates

def extract_images_from_pdf(data: bytes) -> List[Dict[str, str]]:
    """Extract images from PDF with automatic memory optimization for large files."""
    file_size_mb = len(data) / (1024 * 1024)

    # Use memory-mapped processing for large files (>10MB)
    if file_size_mb > 10:
        print(f"🖼️ Large PDF detected ({file_size_mb:.1f}MB), using memory-mapped image extraction...")
        processor = MemoryMappedPDFProcessor()
        return processor.extract_images_streaming(data)
    else:
        # Use standard approach for smaller files
        images = []
        try:
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    if hasattr(page, 'images'):
                        for img_idx, img in enumerate(page.images):
                            try:
                                # Get the image object
                                bbox = (img['x0'], img['top'], img['x1'], img['bottom'])
                                cropped = page.within_bbox(bbox).to_image()

                                # Convert to base64
                                img_buffer = io.BytesIO()
                                cropped.save(img_buffer, format='PNG')
                                img_data = base64.b64encode(img_buffer.getvalue()).decode()

                                images.append({
                                    'data_url': f"data:image/png;base64,{img_data}",
                                    'page': page_num + 1,
                                    'index': img_idx + 1,
                                    'description': f"Image {img_idx + 1} from page {page_num + 1}"
                                })
                            except Exception as e:
                                print(f"Error extracting image {img_idx} from page {page_num}: {e}")
                                continue
        except Exception as e:
            print(f"Error extracting images from PDF: {e}")

        return images

def extract_images_from_docx(data: bytes) -> List[Dict[str, str]]:
    """Extract images from DOCX document."""
    images = []
    try:
        f = io.BytesIO(data)
        doc = Document(f)
        
        # Look for inline shapes (images)
        for rel in doc.part.rels.values():
            if "image" in rel.target_ref:
                try:
                    image_data = rel.target_part.blob
                    img_data = base64.b64encode(image_data).decode()
                    
                    # Determine image format from the relationship
                    img_format = "png"
                    if "jpeg" in rel.target_ref or "jpg" in rel.target_ref:
                        img_format = "jpeg"
                    elif "gif" in rel.target_ref:
                        img_format = "gif"
                    
                    images.append({
                        'data_url': f"data:image/{img_format};base64,{img_data}",
                        'description': f"Document image {len(images) + 1}",
                        'filename': rel.target_ref.split('/')[-1]
                    })
                except Exception as e:
                    print(f"Error extracting image from DOCX: {e}")
                    continue
                    
    except Exception as e:
        print(f"Error processing DOCX images: {e}")
    
    return images

def extract_content_with_metadata(data: bytes, filename: str, content_type: Optional[str] = None) -> Dict[str, any]:
    """Extract text, URLs, and images from document."""
    name = filename.lower()
    content = {
        'text': '',
        'urls': [],
        'images': []
    }
    
    try:
        if name.endswith('.pdf'):
            content['text'] = extract_text_from_pdf(data)
            content['images'] = extract_images_from_pdf(data)
        elif name.endswith('.docx'):
            content['text'] = extract_text_from_docx(data)
            content['images'] = extract_images_from_docx(data)
        elif name.endswith(('.csv','.tsv','.xlsx','.xls')):
            content['text'] = extract_text_from_csv_or_xlsx(data, filename)
        else:
            try:
                content['text'] = data.decode('utf-8', errors='ignore')
            except Exception:
                content['text'] = ''
        
        # Extract URLs from the text content
        content['urls'] = extract_urls_from_text(content['text'])
        
    except Exception as e:
        print(f"Error extracting content from {filename}: {e}")
        content['text'] = ''
    
    return content

def sniff_and_extract(data: bytes, filename: str, content_type: Optional[str] = None) -> str:
    """Legacy function for backward compatibility."""
    content = extract_content_with_metadata(data, filename, content_type)
    return content['text']
