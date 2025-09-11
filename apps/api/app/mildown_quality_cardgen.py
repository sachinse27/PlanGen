#!/usr/bin/env python3
"""
Mildown-Quality Card Generator
Enhanced to match the quality and structure of Mildown's MCAT Anki deck.
"""

import json
import re
from typing import List, Dict, Optional
from .llm_service import LLMService

class MildownQualityCardGenerator:
    """
    Generate flashcards that match or exceed Mildown's quality standards:
    - 100% cloze deletion format with {{c1::term}} syntax
    - Rich HTML formatting with <b>, <i>, <u> tags
    - Hierarchical tagging: Subject::Topic::Subtopic
    - Educational resource integration
    - Clean, consistent structure
    """
    
    def __init__(self):
        self.llm = LLMService()
    
    def generate_cards_from_notes(
        self,
        notes: str, 
        settings: Dict,
        quality: str = "fast",
        extracted_content: Dict = None
    ) -> List[Dict]:
        """Generate Mildown-quality flashcards using advanced prompting."""
        
        self.extracted_content = extracted_content or {'urls': [], 'images': []}
        
        # Build Mildown-quality prompt
        prompt = self._build_mildown_prompt(notes, settings)
        
        mode = "small" if quality == "fast" else "main"
        res = self.llm.call(prompt, mode=mode)
        
        try:
            cards_data = self._parse_llm_response(res.text)
            enhanced_cards = []
            
            for idx, card_data in enumerate(cards_data):
                enhanced_card = self._enhance_card_mildown_style(
                    card_data, settings, card_index=idx
                )
                enhanced_cards.append(enhanced_card)
            
            return enhanced_cards
            
        except Exception as e:
            print(f"Mildown card generation error: {e}")
            return self._create_mildown_fallback_cards(settings)
    
    def _build_mildown_prompt(self, notes: str, settings: Dict) -> str:
        """Build a prompt that generates Mildown-quality cards."""
        
        card_count = settings.get('cardCount', 15)
        
        prompt = f"""You are an expert medical/academic flashcard creator specializing in MILDOWN-QUALITY cards. Create {card_count} flashcards that match the professional standards of the Mildown MCAT deck.

MILDOWN QUALITY STANDARDS:
1. CLOZE DELETION FORMAT: Every card MUST use {{{{c1::key_term}}}} format
2. HTML FORMATTING: Use <b>bold</b>, <i>italic</i>, <u>underline</u> for emphasis
3. HIERARCHICAL TAGS: Subject::Topic::Subtopic format
4. EDUCATIONAL FOCUS: Test key concepts and terminology
5. CLEAN STRUCTURE: Professional, consistent formatting

EXAMPLES OF PERFECT MILDOWN-STYLE CARDS:

Example 1:
Front: "The {{{{c1::mitochondria}}}} is known as the <b>powerhouse</b> of the cell"
Back: "<div><b>ANSWER: The organelle that produces ATP (energy) through cellular respiration</b></div><div><br /></div><div><u>Additional Info:</u> Found in nearly all eukaryotic cells and contains its own DNA</div>"
Tags: ["Biology::Cell_Biology::Organelles"]

Example 2:
Front: "The {{{{c1::prefrontal cortex}}}} is involved in <b>executive functions</b> such as planning and decision-making"
Back: "<div><b>ANSWER: The brain region at the front of the brain responsible for executive functions</b></div><div><br /></div><div><u>Additional Info:</u> Associated with personality and social behavior; damage can cause personality changes</div>"
Tags: ["Biology::Neuroscience::Brain_Regions"]

Example 3:
Front: "{{{{c1::Atomic weight}}}} is the <b>weighted average</b> of the masses of an element's <b>isotopes</b>"
Back: "<div><b>ANSWER: The weighted average of all isotope masses for an element</b></div><div><br /></div><div><u>Additional Info:</u> Each isotope mass is multiplied by its natural abundance</div>"
Tags: ["Chemistry::Atomic_Structure::Isotopes"]

FORMATTING REQUIREMENTS:
- ALWAYS use {{{{c1::key_term}}}} for the most important concept
- Use HTML tags for emphasis: <b>bold</b>, <i>italic</i>, <u>underline</u>
- Structure back content with <div> tags and <br /> breaks
- Create specific, testable questions
- One key concept per card
- CRITICAL: The BACK must directly answer what's in the cloze deletion first
- ANSWER FORMAT: Start with "<b>ANSWER: [direct answer to cloze]</b>" then add additional information
- Use "<u>Additional Info:</u>" section for supplementary details
- The answer should directly explain the concept hidden by {{{{c1::}}}} in the front

HIERARCHICAL TAGGING RULES:
- Format: "MainSubject::Topic::Subtopic"
- Use underscores for multi-word terms: "Cell_Biology"
- Be specific and academic
- Examples: "General_Chemistry::Atomic_Structure", "Biology::Molecular_Biology::DNA_Replication"

CONTENT TO PROCESS:
{notes}

Generate {card_count} MILDOWN-QUALITY cards in this exact JSON format:
[
  {{
    "front": "The {{{{c1::key_term}}}} performs <b>specific function</b> in <i>context</i>",
    "back": "<div>Detailed explanation with <b>emphasis</b></div><div><br /></div><div>Additional context and examples</div>",
    "hierarchicalTags": ["Subject::Topic::Subtopic"],
    "type": "cloze",
    "mildownQuality": true
  }}
]

CRITICAL: Use ONLY information from the content above. Every card must use cloze deletion format and proper HTML formatting."""

        return prompt
    
    def _parse_llm_response(self, response_text: str) -> List[Dict]:
        """Parse LLM response and extract card data."""
        text = response_text.strip()
        
        # Remove markdown code blocks
        if text.startswith('```json'):
            text = text[7:]
        if text.endswith('```'):
            text = text[:-3]
        text = text.strip()
        
        # Try to parse JSON
        try:
            data = json.loads(text)
            if isinstance(data, dict) and "cards" in data:
                data = data["cards"]
            return data
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            print(f"Raw response: {text[:500]}...")
            # Try to extract JSON from the text
            return self._extract_json_from_text(text)
    
    def _extract_json_from_text(self, text: str) -> List[Dict]:
        """Extract JSON array from text that might have extra content."""
        # Look for array start and end
        start_idx = text.find('[')
        end_idx = text.rfind(']')
        
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            json_str = text[start_idx:end_idx + 1]
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                pass
        
        # Fallback: return empty list
        return []
    
    def _enhance_card_mildown_style(self, card_data: Dict, settings: Dict, card_index: int = 0) -> Dict:
        """Enhance card with Mildown-style features and structure."""
        
        enhanced_card = {
            "front": card_data.get("front", ""),
            "back": card_data.get("back", ""),
            "type": "cloze"  # All Mildown cards are cloze deletion
        }
        
        # Ensure cloze deletion format
        front = enhanced_card["front"]
        if "{{c1::" not in front:
            # Try to convert to cloze format by finding key terms
            front = self._convert_to_cloze_format(front)
            enhanced_card["front"] = front
        
        # Add fill-in-the-blank structure
        enhanced_card["fillInTheBlank"] = {
            "question": front,
            "blanks": self._extract_cloze_terms(front)
        }
        
        # Add hierarchical tags (Mildown standard)
        hierarchical_tags = card_data.get("hierarchicalTags", [])
        if not hierarchical_tags:
            # Generate default hierarchical tag based on content
            hierarchical_tags = [self._generate_hierarchical_tag(front, settings)]
        
        enhanced_card["hierarchicalTags"] = hierarchical_tags
        enhanced_card["tags"] = [tag.split("::")[-1] for tag in hierarchical_tags]  # Extract last part for regular tags
        
        # Add strategic image (Mildown has images for many cards)
        if settings.get('includeImages', True):
            enhanced_card.update(self._add_strategic_image(card_data, card_index))
        
        # Add educational resources (enhanced beyond Mildown)
        enhanced_card["references"] = self._generate_educational_references(front)
        
        # Mark as Mildown quality
        enhanced_card["mildownQuality"] = True
        enhanced_card["hasHtmlFormatting"] = True
        
        return enhanced_card
    
    def _convert_to_cloze_format(self, question: str) -> str:
        """Convert a regular question to cloze deletion format."""
        # Simple heuristic: find key terms that could be cloze deleted
        
        # Look for capitalized terms (likely proper nouns or important concepts)
        capitalized_terms = re.findall(r'\\b[A-Z][a-z]+(?:\\s+[A-Z][a-z]+)*\\b', question)
        
        if capitalized_terms:
            # Use the first capitalized term as cloze
            term = capitalized_terms[0]
            return question.replace(term, f"{{{{c1::{term}}}}}", 1)
        
        # Look for scientific terms ending in common suffixes
        scientific_terms = re.findall(r'\\b\\w*(?:tion|sis|ism|ase|ine|ate|ide)\\b', question)
        
        if scientific_terms:
            term = scientific_terms[0]
            return question.replace(term, f"{{{{c1::{term}}}}}", 1)
        
        # Fallback: return original question
        return question
    
    def _extract_cloze_terms(self, cloze_question: str) -> List[str]:
        """Extract the terms from cloze deletion format."""
        matches = re.findall(r'\\{\\{c\\d+::([^}]+)\\}\\}', cloze_question)
        return matches
    
    def _generate_hierarchical_tag(self, question: str, settings: Dict) -> str:
        """Generate a hierarchical tag based on question content."""
        subject = settings.get('subject', 'Study_Material')
        
        # Simple keyword-based classification
        question_lower = question.lower()
        
        if any(word in question_lower for word in ['cell', 'mitochondria', 'dna', 'protein']):
            return f"{subject}::Biology::Cell_Biology"
        elif any(word in question_lower for word in ['atom', 'molecule', 'chemical', 'reaction']):
            return f"{subject}::Chemistry::General_Chemistry"
        elif any(word in question_lower for word in ['force', 'energy', 'wave', 'quantum']):
            return f"{subject}::Physics::General_Physics"
        elif any(word in question_lower for word in ['anatomy', 'organ', 'system', 'body']):
            return f"{subject}::Biology::Anatomy"
        else:
            return f"{subject}::General::Concepts"
    
    def _add_strategic_image(self, card_data: Dict, card_index: int) -> Dict:
        """Add images ONLY from PDF document with intelligent selection."""
        image_data = {}
        
        # Check if we have extracted images from PDF
        extracted_images = self.extracted_content.get('images', [])
        
        if not extracted_images:
            image_data["hasImage"] = False
            return image_data
        
        # Filter for quality images only
        quality_images = [img for img in extracted_images if self._is_quality_image(img)]
        
        if not quality_images:
            image_data["hasImage"] = False
            return image_data
        
        # Intelligent image selection based on card content
        front_text = card_data.get('front', '').lower()
        back_text = card_data.get('back', '').lower()
        combined_text = f"{front_text} {back_text}"
        
        # Only add images if the card content suggests visual elements are relevant
        if self._should_have_image(combined_text):
            # Find best matching image or use rotation for quality images
            best_image = self._select_best_image(quality_images, combined_text, card_index)
            
            if best_image:
                # Enhance image for better readability
                enhanced_image_url = self._enhance_image_for_readability(best_image['data_url'])
                
                image_data["imageUrl"] = enhanced_image_url
                image_data["imageDescription"] = best_image.get('description', f'Relevant figure from document')
                image_data["hasImage"] = True
            else:
                image_data["hasImage"] = False
        else:
            # This card doesn't need an image
            image_data["hasImage"] = False
        
        return image_data
    
    def _is_quality_image(self, image_info: Dict) -> bool:
        """Check if image meets quality standards with enhanced detection for readability."""
        import base64
        from PIL import Image
        import io
        
        data_url = image_info.get('data_url', '')
        
        # Skip very small images (likely icons or decorative)
        # Temporarily lowered for testing - change back to 8000 for production
        if len(data_url) < 1000:  # Less than ~750B base64 (for testing only)
            return False
        
        # Skip very large images that might be full page scans
        if len(data_url) > 3000000:  # More than ~2.2MB base64 (increased for high-res diagrams)
            return False
            
        # Skip if image description suggests it's decorative or non-educational
        description = image_info.get('description', '').lower()
        skip_keywords = [
            'icon', 'logo', 'button', 'decoration', 'header', 'footer', 
            'background', 'border', 'divider', 'separator', 'watermark',
            'page number', 'copyright', 'banner'
        ]
        if any(keyword in description for keyword in skip_keywords):
            return False
        
        # Prefer images with educational descriptions
        educational_keywords = [
            'diagram', 'chart', 'graph', 'figure', 'illustration', 'table',
            'structure', 'anatomy', 'model', 'process', 'cycle', 'flow',
            'comparison', 'example', 'data', 'result', 'analysis', 'formula',
            'equation', 'circuit', 'pathway', 'mechanism', 'timeline'
        ]
        has_educational_content = any(keyword in description for keyword in educational_keywords)
        
        # Try to analyze actual image properties for quality assessment
        try:
            # Extract base64 data from data URL
            if 'base64,' in data_url:
                base64_data = data_url.split('base64,')[1]
                image_data = base64.b64decode(base64_data)
                
                # Open image with PIL
                image = Image.open(io.BytesIO(image_data))
                width, height = image.size
                
                # Quality criteria based on dimensions and content
                min_dimension = min(width, height)
                max_dimension = max(width, height)
                aspect_ratio = max_dimension / min_dimension if min_dimension > 0 else 1
                
                # Skip very small images (likely not readable)
                if min_dimension < 100:
                    return False
                
                # Skip extremely wide/tall images (likely page margins or decorative)
                if aspect_ratio > 10:
                    return False
                
                # Prefer medium to large images that are likely to contain readable text
                if has_educational_content:
                    return True  # Always include educational content regardless of size
                
                # For images without clear descriptions, use improved heuristics
                # Favor images that are large enough to contain readable text
                if min_dimension >= 200 and len(data_url) >= 15000:
                    return True
                
                # Include smaller images if they're reasonably sized and not too compressed
                if min_dimension >= 150 and len(data_url) >= 12000:
                    return True
                    
        except Exception as e:
            # If image analysis fails, fall back to size-based heuristics
            print(f"Image analysis failed: {e}")
            pass
        
        # If description suggests educational content, include it
        if has_educational_content:
            return True
            
        # Fallback: more lenient size-based filtering
        # Accept a wider range of sizes to capture more quality images
        return 12000 <= len(data_url) <= 1500000  # Between ~9KB and ~1.1MB
    
    def _should_have_image(self, text: str) -> bool:
        """Determine if a card should have an image based on content."""
        # Keywords that suggest visual content would be helpful
        visual_keywords = [
            # Biology/Anatomy
            'anatomy', 'structure', 'organ', 'cell', 'tissue', 'diagram', 'system',
            'muscle', 'bone', 'brain', 'heart', 'lung', 'kidney', 'liver',
            'chromosome', 'dna', 'rna', 'protein', 'enzyme', 'molecule',
            
            # Chemistry
            'molecule', 'compound', 'reaction', 'bond', 'structure', 'formula',
            'periodic table', 'element', 'atom', 'electron', 'proton', 'neutron',
            'crystal', 'molecular', 'chemical structure',
            
            # Physics
            'wave', 'particle', 'force', 'field', 'circuit', 'diagram',
            'graph', 'motion', 'trajectory', 'electromagnetic', 'spectrum',
            
            # General visual concepts
            'graph', 'chart', 'diagram', 'figure', 'illustration', 'image',
            'picture', 'drawing', 'sketch', 'model', 'representation',
            'flowchart', 'timeline', 'process', 'cycle', 'pathway',
            'comparison', 'table', 'data', 'plot', 'visualization'
        ]
        
        # Check if the text contains visual-related keywords
        text_words = text.split()
        return any(keyword in text for keyword in visual_keywords)
    
    def _select_best_image(self, quality_images: List[Dict], text: str, card_index: int) -> Dict:
        """Select the most relevant image from quality images with smart subject filtering."""
        if not quality_images:
            return None
        
        # Detect subject area from card text
        subject_area = self._detect_subject_area(text)
        
        # Filter images by subject relevance first
        subject_relevant_images = self._filter_images_by_subject(quality_images, subject_area, text)
        
        # If no subject-relevant images found, be more restrictive about showing images
        if not subject_relevant_images:
            # Only show images if there's strong content match or explicit visual keywords
            if not self._has_strong_visual_content(text):
                return None
            # Fall back to general educational images only
            subject_relevant_images = [img for img in quality_images 
                                     if self._is_general_educational_image(img)]
        
        # If still no relevant images, don't show an image
        if not subject_relevant_images:
            return None
        
        # Try to match image description with card content from relevant images
        best_image = None
        best_score = 0
        text_lower = text.lower()
        
        for image in subject_relevant_images:
            description = image.get('description', '').lower()
            score = 0
            
            # Score based on keyword matching
            common_words = set(text_lower.split()) & set(description.split())
            score += len(common_words) * 3  # Increased weight for direct matches
            
            # Bonus for educational keywords in image description
            educational_keywords = [
                'diagram', 'chart', 'figure', 'structure', 'anatomy',
                'process', 'cycle', 'model', 'illustration'
            ]
            score += sum(1 for keyword in educational_keywords if keyword in description)
            
            # Bonus for subject-specific keywords
            if subject_area == 'biology':
                bio_keywords = ['cell', 'organ', 'tissue', 'anatomy', 'physiology', 'organism', 'system']
                score += sum(2 for keyword in bio_keywords if keyword in description) * 2
            elif subject_area == 'chemistry':
                chem_keywords = ['molecule', 'compound', 'reaction', 'element', 'bond', 'formula']
                score += sum(2 for keyword in chem_keywords if keyword in description) * 2
            elif subject_area == 'physics':
                physics_keywords = ['force', 'energy', 'wave', 'field', 'particle', 'motion']
                score += sum(2 for keyword in physics_keywords if keyword in description) * 2
            
            if score > best_score:
                best_score = score
                best_image = image
        
        # Only return image if there's a meaningful match
        if best_score >= 2:  # Require minimum relevance score
            # Final AI-powered relevance check before returning image
            if self._ai_evaluate_image_relevance(best_image, text):
                return best_image
            else:
                print(f"🤖 AI evaluation rejected image for card: {text[:50]}...")
                return None
        
        return None
    
    def _detect_subject_area(self, text: str) -> str:
        """Detect the subject area from card text for better image filtering."""
        text_lower = text.lower()
        
        # Biology keywords
        biology_keywords = [
            'cell', 'organ', 'tissue', 'anatomy', 'physiology', 'organism', 'dna', 'rna',
            'protein', 'enzyme', 'mitochondria', 'nucleus', 'membrane', 'gene', 'chromosome',
            'nervous', 'brain', 'heart', 'lung', 'kidney', 'liver', 'muscle', 'bone',
            'hormone', 'neuron', 'synapse', 'homeostasis', 'metabolism', 'respiration',
            'photosynthesis', 'evolution', 'species', 'ecosystem', 'bacteria', 'virus'
        ]
        
        # Chemistry keywords  
        chemistry_keywords = [
            'molecule', 'compound', 'reaction', 'element', 'bond', 'formula', 'atom',
            'electron', 'proton', 'neutron', 'periodic', 'table', 'chemical', 'solution',
            'acid', 'base', 'ph', 'oxidation', 'reduction', 'catalyst', 'polymer',
            'organic', 'inorganic', 'ionic', 'covalent', 'molecular', 'mole', 'molarity'
        ]
        
        # Physics keywords
        physics_keywords = [
            'force', 'energy', 'wave', 'field', 'particle', 'motion', 'velocity', 'acceleration',
            'momentum', 'gravity', 'electromagnetic', 'quantum', 'photon', 'electron', 'mass',
            'charge', 'current', 'voltage', 'resistance', 'magnetic', 'electric', 'nuclear',
            'thermodynamics', 'entropy', 'frequency', 'wavelength', 'interference', 'diffraction'
        ]
        
        # Count matches for each subject
        bio_count = sum(1 for keyword in biology_keywords if keyword in text_lower)
        chem_count = sum(1 for keyword in chemistry_keywords if keyword in text_lower)  
        physics_count = sum(1 for keyword in physics_keywords if keyword in text_lower)
        
        # Return subject with highest count
        if bio_count >= chem_count and bio_count >= physics_count and bio_count > 0:
            return 'biology'
        elif chem_count >= physics_count and chem_count > 0:
            return 'chemistry'
        elif physics_count > 0:
            return 'physics'
        else:
            return 'general'
    
    def _filter_images_by_subject(self, images: List[Dict], subject_area: str, text: str) -> List[Dict]:
        """Filter images to only include those relevant to the detected subject area with strict cross-subject blocking."""
        if subject_area == 'general':
            return images
            
        relevant_images = []
        text_lower = text.lower()
        
        # Define strict exclusion patterns for cross-contamination
        chemistry_exclusions = [
            'periodic', 'table', 'element', 'alkali', 'halogen', 'noble', 'gas',
            'transition', 'metal', 'atomic', 'number', 'chemical', 'symbol',
            'compound', 'molecule', 'formula', 'equation', 'reaction'
        ]
        
        biology_exclusions = [
            'periodic', 'table', 'element', 'compound', 'molecule', 'formula',
            'equation', 'reaction', 'alkali', 'halogen', 'transition'
        ]
        
        physics_exclusions = [
            'periodic', 'table', 'element', 'anatomy', 'organ', 'tissue',
            'brain', 'heart', 'lung', 'muscle'
        ]
        
        for image in images:
            description = image.get('description', '').lower()
            
            # First check for exclusions based on subject area
            if subject_area == 'biology':
                # STRICT: Exclude any chemistry/physics content
                if any(excl in description for excl in biology_exclusions):
                    print(f"🚫 Excluding chemistry/physics image for biology card: {description[:50]}...")
                    continue
                    
                # Then check for positive biology matches
                bio_image_keywords = [
                    'anatomy', 'cell', 'organ', 'tissue', 'organism', 'system', 'body',
                    'brain', 'heart', 'lung', 'muscle', 'bone', 'nerve', 'blood',
                    'neuron', 'cortex', 'lobe', 'hemisphere', 'neural', 'nervous'
                ]
                if any(keyword in description for keyword in bio_image_keywords):
                    relevant_images.append(image)
                    print(f"✅ Including biology image: {description[:50]}...")
                    
            elif subject_area == 'chemistry':
                # STRICT: Exclude any biology/physics content  
                if any(excl in description for excl in chemistry_exclusions):
                    print(f"🚫 Excluding biology/physics image for chemistry card: {description[:50]}...")
                    continue
                    
                # Then check for positive chemistry matches
                chem_image_keywords = [
                    'molecule', 'compound', 'reaction', 'formula', 'structure', 'bond',
                    'periodic', 'table', 'element', 'chemical', 'equation', 'atom'
                ]
                if any(keyword in description for keyword in chem_image_keywords):
                    relevant_images.append(image)
                    print(f"✅ Including chemistry image: {description[:50]}...")
                    
            elif subject_area == 'physics':
                # STRICT: Exclude any biology/chemistry content
                if any(excl in description for excl in physics_exclusions):
                    print(f"🚫 Excluding biology/chemistry image for physics card: {description[:50]}...")
                    continue
                    
                # Then check for positive physics matches
                physics_image_keywords = [
                    'force', 'energy', 'wave', 'field', 'particle', 'circuit', 'magnetic',
                    'electric', 'motion', 'diagram', 'graph', 'oscillation', 'spectrum'
                ]
                if any(keyword in description for keyword in physics_image_keywords):
                    relevant_images.append(image)
                    print(f"✅ Including physics image: {description[:50]}...")
        
        print(f"📊 Subject filtering results: {len(relevant_images)}/{len(images)} images passed {subject_area} filter")
        return relevant_images
    
    def _has_strong_visual_content(self, text: str) -> bool:
        """Check if text explicitly mentions visual elements that would benefit from images."""
        strong_visual_keywords = [
            'diagram', 'figure', 'chart', 'graph', 'illustration', 'image', 'picture',
            'drawing', 'sketch', 'model', 'representation', 'structure', 'anatomy',
            'flowchart', 'timeline', 'process', 'cycle', 'pathway', 'shown', 'depicted'
        ]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in strong_visual_keywords)
    
    def _is_general_educational_image(self, image: Dict) -> bool:
        """Check if an image is generally educational (not subject-specific)."""
        description = image.get('description', '').lower()
        general_educational_keywords = [
            'diagram', 'chart', 'figure', 'illustration', 'model', 'process',
            'cycle', 'timeline', 'flowchart', 'comparison', 'overview'
        ]
        return any(keyword in description for keyword in general_educational_keywords)
    
    def _enhance_image_for_readability(self, data_url: str) -> str:
        """Enhance image quality and size for better readability in flashcards."""
        import base64
        from PIL import Image, ImageEnhance, ImageFilter
        import io
        
        try:
            # Extract base64 data from data URL
            if 'base64,' not in data_url:
                return data_url  # Return original if not base64
                
            header, base64_data = data_url.split('base64,')
            image_data = base64.b64decode(base64_data)
            
            # Open image with PIL
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if necessary (for processing)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Get current dimensions
            width, height = image.size
            min_dimension = min(width, height)
            max_dimension = max(width, height)
            
            # UPSCALE small images to improve text readability
            if min_dimension < 400:  # If smallest side is less than 400px
                # Calculate scale factor to make smallest side at least 500px
                scale_factor = 500 / min_dimension
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
                
                # Use LANCZOS resampling for better quality upscaling
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                print(f"Upscaled image from {width}x{height} to {new_width}x{new_height}")
            
            # ENSURE maximum dimension doesn't exceed 1200px to keep file size reasonable
            elif max_dimension > 1200:
                scale_factor = 1200 / max_dimension
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                print(f"Downscaled image from {width}x{height} to {new_width}x{new_height}")
            
            # ENHANCE image quality for better text readability
            # Increase sharpness to make text more crisp
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.3)  # 30% more sharp
            
            # Slightly increase contrast to make text stand out more
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.1)  # 10% more contrast
            
            # Convert back to bytes with higher quality
            output_buffer = io.BytesIO()
            
            # Use higher quality JPEG compression (95% quality instead of default 75%)
            image.save(output_buffer, format='JPEG', quality=95, optimize=True)
            
            # Convert back to base64 data URL
            enhanced_data = base64.b64encode(output_buffer.getvalue()).decode('utf-8')
            enhanced_data_url = f"data:image/jpeg;base64,{enhanced_data}"
            
            print(f"Enhanced image: {len(data_url)} -> {len(enhanced_data_url)} bytes")
            return enhanced_data_url
            
        except Exception as e:
            print(f"Image enhancement failed: {e}")
            return data_url  # Return original image if enhancement fails
    
    def _ai_evaluate_image_relevance(self, image: Dict, card_text: str) -> bool:
        """Use AI to evaluate whether an image is relevant to the flashcard content."""
        try:
            # Extract key information
            image_description = image.get('description', 'No description available')
            card_front = card_text[:200]  # Limit to first 200 chars to avoid token limits
            
            # Create evaluation prompt
            evaluation_prompt = f"""
You are an expert educational content reviewer. Your task is to determine if an image is RELEVANT and HELPFUL for a specific flashcard.

FLASHCARD CONTENT:
{card_front}

IMAGE DESCRIPTION:
{image_description}

EVALUATION CRITERIA:
- The image should directly relate to the flashcard topic
- The image should help students understand or remember the concept
- Cross-subject images are NOT relevant (e.g., chemistry diagrams for biology cards)
- Generic or unrelated images should be rejected

EXAMPLES:
✅ RELEVANT: "Biology card about heart anatomy" + "Diagram of human heart chambers"
✅ RELEVANT: "Physics card about wave properties" + "Wave interference pattern diagram"
❌ NOT RELEVANT: "Biology card about neurons" + "Periodic table of elements"
❌ NOT RELEVANT: "Chemistry card about molecules" + "Diagram of human digestive system"

Please respond with ONLY one word: "RELEVANT" or "NOT_RELEVANT"
"""
            
            # Use small/fast model for quick evaluation
            result = self.llm.call(evaluation_prompt, mode="small")
            response = result.text.strip().upper()
            
            # Parse response
            is_relevant = "RELEVANT" in response and "NOT_RELEVANT" not in response
            
            print(f"🤖 AI Image Evaluation: {image_description[:50]}... -> {'RELEVANT' if is_relevant else 'NOT_RELEVANT'}")
            
            return is_relevant
            
        except Exception as e:
            print(f"🤖 AI evaluation failed: {e}, defaulting to ACCEPT")
            # If AI evaluation fails, default to accepting the image (fallback to existing logic)
            return True
    
    def _generate_educational_references(self, question: str) -> Dict:
        """Generate educational references like Mildown's Khan Academy links."""
        import urllib.parse
        
        # Extract key terms from question for search - fix the regex patterns
        key_terms = re.sub(r'\{\{c\d+::(.*?)\}\}', r'\1', question)  # Extract cloze content properly
        key_terms = re.sub(r'<[^>]+>', '', key_terms)  # Remove HTML tags
        key_terms = key_terms.strip()
        
        # Clean up and limit length
        key_terms = ' '.join(key_terms.split()[:8])  # Limit to first 8 words
        
        # Extract main topic from cloze content for better search
        cloze_match = re.search(r'\{\{c\d+::(.*?)\}\}', question)
        main_topic = cloze_match.group(1) if cloze_match else key_terms.split()[0] if key_terms else "biology"
        
        # URL-encode the search terms properly
        search_terms = urllib.parse.quote_plus(key_terms)
        topic_search = urllib.parse.quote_plus(main_topic)
        
        return {
            "educationalLinks": [
                f"https://www.khanacademy.org/search?query={search_terms}",
                f"https://www.coursera.org/search?query={topic_search}"
            ],
            "videoLinks": [
                f"https://www.youtube.com/results?search_query={search_terms}+tutorial"
            ],
            "suggestedSearches": [
                f"{main_topic} tutorial",
                f"{main_topic} explanation", 
                f"how {main_topic} works"
            ]
        }
    
    def _create_mildown_fallback_cards(self, settings: Dict) -> List[Dict]:
        """Create fallback cards in Mildown style when generation fails."""
        return [
            {
                "front": "The {{c1::mitochondria}} is known as the <b>powerhouse</b> of the cell",
                "back": "<div>Mitochondria produce <b>ATP (energy)</b> through <i>cellular respiration</i></div><div><br /></div><div>Found in nearly all eukaryotic cells</div>",
                "type": "cloze",
                "fillInTheBlank": {
                    "question": "The {{c1::mitochondria}} is known as the <b>powerhouse</b> of the cell",
                    "blanks": ["mitochondria"]
                },
                "hierarchicalTags": ["Biology::Cell_Biology::Organelles"],
                "tags": ["Organelles"],
                "references": {
                    "educationalLinks": ["https://www.khanacademy.org/search?query=mitochondria"],
                    "videoLinks": ["https://www.youtube.com/results?search_query=mitochondria+tutorial"],
                    "suggestedSearches": ["mitochondria tutorial", "mitochondria explanation", "how mitochondria works"]
                },
                "mildownQuality": True,
                "hasHtmlFormatting": True
            }
        ]

# Create global instance for compatibility
mildown_generator = MildownQualityCardGenerator()

def generate_mildown_quality_cards(notes: str, settings: Dict = None, quality: str = "fast", extracted_content: Dict = None) -> List[Dict]:
    """Generate Mildown-quality flashcards."""
    if settings is None:
        settings = {
            'includeImages': True,
            'includeVideoLinks': True,
            'useHierarchicalTags': True,
            'useFillInTheBlank': True,
            'subject': 'MCAT',
            'difficultyLevel': 'intermediate',
            'cardCount': 15
        }
    
    return mildown_generator.generate_cards_from_notes(notes, settings, quality, extracted_content)