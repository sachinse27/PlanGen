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
                image_data["imageUrl"] = best_image['data_url']
                image_data["imageDescription"] = best_image.get('description', f'Relevant figure from document')
                image_data["hasImage"] = True
            else:
                image_data["hasImage"] = False
        else:
            # This card doesn't need an image
            image_data["hasImage"] = False
        
        return image_data
    
    def _is_quality_image(self, image_info: Dict) -> bool:
        """Check if image meets quality standards with improved detection."""
        data_url = image_info.get('data_url', '')
        
        # Skip very small images (likely low quality or decorative)
        if len(data_url) < 15000:  # Less than ~11KB base64 (more restrictive)
            return False
        
        # Skip very large images that might be full page scans
        if len(data_url) > 2000000:  # More than ~1.5MB base64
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
            'comparison', 'example', 'data', 'result', 'analysis'
        ]
        has_educational_content = any(keyword in description for keyword in educational_keywords)
        
        # If description suggests educational content, it's likely a quality image
        if has_educational_content:
            return True
            
        # For images without clear descriptions, use size-based heuristics
        # Medium-sized images are more likely to be diagrams/figures than tiny icons or huge page scans
        return 25000 <= len(data_url) <= 500000  # Between ~18KB and ~375KB
    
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
        """Select the most relevant image from quality images."""
        if not quality_images:
            return None
        
        # Try to match image description with card content
        best_image = None
        best_score = 0
        
        # Extract key terms from card text for matching
        text_lower = text.lower()
        
        for image in quality_images:
            description = image.get('description', '').lower()
            score = 0
            
            # Score based on keyword matching
            common_words = set(text_lower.split()) & set(description.split())
            score += len(common_words) * 2  # Bonus for matching words
            
            # Bonus for educational keywords in image description
            educational_keywords = [
                'diagram', 'chart', 'figure', 'structure', 'anatomy',
                'process', 'cycle', 'model', 'illustration'
            ]
            score += sum(1 for keyword in educational_keywords if keyword in description)
            
            if score > best_score:
                best_score = score
                best_image = image
        
        # If no good match found, use rotation among quality images
        if best_score == 0:
            return quality_images[card_index % len(quality_images)]
        
        return best_image
    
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