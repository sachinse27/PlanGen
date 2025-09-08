import json
import re
from typing import List, Dict, Optional
from .llm_service import LLMService
from .visual_enhancement_service import visual_service
import requests

class EnhancedCardGenerator:
    def __init__(self):
        self.llm = LLMService()
    
    def generate_cards_from_notes(
        self,
        notes: str, 
        settings: Dict,
        quality: str = "fast",
        extracted_content: Dict = None
    ) -> List[Dict]:
        """Generate enhanced flashcards using only input content and extracted assets."""
        
        # Store extracted content for use in card enhancement
        self.extracted_content = extracted_content or {'urls': [], 'images': []}
        
        # Build enhanced prompt based on settings
        prompt = self._build_enhanced_prompt(notes, settings)
        
        mode = "small" if quality == "fast" else "main"
        res = self.llm.call(prompt, mode=mode)
        
        try:
            cards_data = self._parse_llm_response(res.text)
            enhanced_cards = []
            
            # Process cards using only input content
            for card_data in cards_data:
                enhanced_card = self._enhance_card_with_extracted_content(card_data, settings)
                enhanced_cards.append(enhanced_card)
            
            return enhanced_cards
            
        except Exception as e:
            # Fallback with enhanced features
            return self._create_fallback_cards(settings)
    
    def _build_enhanced_prompt(self, notes: str, settings: Dict) -> str:
        """Build an advanced prompt based on user settings with strict input-only constraints."""
        
        base_prompt = f"""You are a flashcard generator that creates Q&A based STRICTLY on the provided input content ONLY.

CRITICAL INPUT-ONLY CONSTRAINTS:
- You MUST ONLY use information explicitly stated in the input notes below
- Do NOT add any external knowledge, facts, or information not present in the input
- Do NOT expand explanations beyond what is written in the input
- Do NOT suggest content from your general knowledge
- If the input lacks sufficient detail for a complete answer, create partial cards based only on what's provided

Create {settings.get('cardCount', 20)} flashcards using ONLY the content from the input notes.

REQUIREMENTS:
- Base all content strictly on the input notes provided below
- Extract key concepts, facts, and relationships ONLY from the input text
- Maintain accuracy by not adding external information
"""

        if settings.get('useFillInTheBlank', True):
            base_prompt += """
- Format: Fill-in-the-blank style (use {{c1::answer}} format for blanks)
- Create blanks only for terms and concepts explicitly mentioned in the input
"""

        if settings.get('useHierarchicalTags', True):
            base_prompt += """
- Tags: Create hierarchical format based on topics mentioned in the input
- Use subject matter and subtopics found in the input text only
"""

        if settings.get('includeVideoLinks', False):
            base_prompt += """
- Video links: Only suggest search terms for concepts explicitly mentioned in the input
- Do not recommend specific videos unless mentioned in the input
"""

        if settings.get('includeImages', True):
            base_prompt += """
- Images: Only describe diagrams, figures, or visual content referenced in the input
- If input mentions diagrams/images, describe them based on the text description
- Do not suggest visual content not referenced in the input
"""

        base_prompt += f"""

INPUT CONTENT TO PROCESS (use ONLY this information):
{notes[:3000]}

Return a JSON array where each card uses ONLY information from the input above:
{{
  "front": "Question based only on input content",
  "back": "Answer using only information from the input",
  "fillInTheBlank": {{
    "question": "Question with {{{{c1::term from input}}}}",
    "blanks": ["term found in input"]
  }},
  "hierarchicalTags": ["Topics based on input content structure"],
  "imagePrompt": "Description only if input references visual content",
  "videoLinks": {{
    "khanAcademy": "Search terms for concepts in input only",
    "youtube": "Search terms for concepts in input only"
  }},
  "type": "cloze"
}}

REMEMBER: Use ONLY the input content above. Do not add external knowledge or expand beyond what is explicitly provided."""

        return base_prompt
    
    def _parse_llm_response(self, response_text: str) -> List[Dict]:
        """Parse LLM response and extract card data."""
        text = response_text.strip()
        
        # Remove markdown code blocks
        if text.startswith('```json'):
            text = text[7:]
        if text.endswith('```'):
            text = text[:-3]
        text = text.strip()
        
        data = json.loads(text)
        if isinstance(data, dict) and "cards" in data:
            data = data["cards"]
            
        return data
    
    def _enhance_card_with_extracted_content(self, card_data: Dict, settings: Dict) -> Dict:
        """Enhance a single card using only extracted content from the input document."""
        enhanced_card = {
            "front": card_data.get("front", ""),
            "back": card_data.get("back", ""),
            "type": "cloze" if settings.get('useFillInTheBlank', True) else "basic"
        }
        
        # Add fill-in-the-blank formatting
        if settings.get('useFillInTheBlank', True):
            enhanced_card["fillInTheBlank"] = card_data.get("fillInTheBlank", {
                "question": card_data.get("front", ""),
                "blanks": []
            })
        
        # Add hierarchical tags based on input content
        if settings.get('useHierarchicalTags', True):
            enhanced_card["hierarchicalTags"] = card_data.get("hierarchicalTags", [
                f"{settings.get('subject', 'Study Material')}::General"
            ])
            # Also keep regular tags for backward compatibility
            enhanced_card["tags"] = [tag.split("::")[-1] for tag in enhanced_card["hierarchicalTags"]]
        
        # Use extracted images from document instead of DALL-E
        if settings.get('includeImages', True):
            extracted_images = getattr(self, 'extracted_content', {}).get('images', [])
            if extracted_images:
                # Use the first available extracted image, or rotate through them
                card_index = len(enhanced_card.get("front", "")) % len(extracted_images)
                selected_image = extracted_images[card_index]
                enhanced_card["imageUrl"] = selected_image['data_url']
                enhanced_card["imagePrompt"] = selected_image.get('description', 'Extracted from document')
            else:
                # No extracted images available - skip image for input-only approach
                enhanced_card["imagePrompt"] = "No images found in source document"
        
        # Use extracted URLs from document and create dual-link system
        if settings.get('includeVideoLinks', True):
            extracted_urls = getattr(self, 'extracted_content', {}).get('urls', [])
            document_links = [url for url in extracted_urls if 'youtube.com' in url or 'khanacademy.org' in url]
            
            enhanced_card["videoLinks"] = {
                "documentLinks": document_links,
                "plangenSuggestions": self._suggest_educational_content(card_data.get("front", ""))
            }
        
        return enhanced_card
    
    def _suggest_educational_content(self, topic: str) -> List[str]:
        """Suggest educational content search terms based on the topic from input."""
        # Create search suggestions based only on terms found in the input
        topic_clean = re.sub(r'[^a-zA-Z0-9\s]', '', topic).strip()
        return [
            f"{topic_clean} tutorial",
            f"{topic_clean} explanation", 
            f"{topic_clean} study guide"
        ]
    
    def _enhance_card(self, card_data: Dict, settings: Dict) -> Dict:
        """Legacy method - redirects to input-only enhancement."""
        return self._enhance_card_with_extracted_content(card_data, settings)
    
    def _generate_image_placeholder(self, prompt: str) -> str:
        """Generate educational placeholder image URL."""
        # Extract key terms from prompt for a meaningful placeholder
        key_terms = prompt.replace("Educational diagram:", "").strip()[:50]
        encoded_prompt = requests.utils.quote(f"🔬 {key_terms}")
        # Use a professional blue color scheme for educational placeholders
        return f"https://via.placeholder.com/500x350/1e3a8a/ffffff?text={encoded_prompt}"
    
    def _suggest_khan_academy_link(self, topic: str) -> str:
        """Suggest Khan Academy content based on topic."""
        topic_clean = re.sub(r'[^a-zA-Z0-9\s]', '', topic).strip()
        return f"Search: {topic_clean} Khan Academy"
    
    def _suggest_youtube_search(self, topic: str) -> str:
        """Suggest YouTube search terms based on topic."""
        topic_clean = re.sub(r'[^a-zA-Z0-9\s]', '', topic).strip()
        return f"{topic_clean} explained tutorial"
    
    def _generate_visual_cards(self, notes: str, settings: Dict) -> List[Dict]:
        """Generate image-based visual cards for enhanced learning."""
        try:
            # Extract main topic from notes
            topic_prompt = f"Extract the main scientific/educational topic from these notes in 2-3 words: {notes[:500]}"
            topic_response = self.llm.call(topic_prompt, mode="small")
            main_topic = topic_response.text.strip().replace('"', '')
            
            # Generate 1-2 visual cards to avoid API timeout
            visual_count = min(2, max(1, settings.get('cardCount', 20) // 10))  # 10% visual cards
            visual_cards = visual_service.create_visual_learning_set(main_topic, notes, visual_count)
            
            # Enhance each visual card with settings
            enhanced_visual_cards = []
            for card in visual_cards:
                enhanced_card = self._enhance_card(card, settings)
                enhanced_card["isVisual"] = True
                enhanced_visual_cards.append(enhanced_card)
            
            return enhanced_visual_cards
            
        except Exception as e:
            print(f"Visual card generation error: {e}")
            return []

    def _create_fallback_cards(self, settings: Dict) -> List[Dict]:
        """Create fallback cards with enhanced features when LLM fails."""
        fallback_card = {
            "front": "What is the powerhouse of the cell?",
            "back": "The mitochondria is known as the powerhouse of the cell because it produces ATP through cellular respiration.",
            "type": "cloze" if settings.get('useFillInTheBlank', True) else "basic"
        }
        
        if settings.get('useFillInTheBlank', True):
            fallback_card["fillInTheBlank"] = {
                "question": "The {{c1::mitochondria}} is known as the powerhouse of the cell.",
                "blanks": ["mitochondria"]
            }
        
        if settings.get('useHierarchicalTags', True):
            fallback_card["hierarchicalTags"] = ["Biology::Cell_Biology::Organelles::Mitochondria"]
            fallback_card["tags"] = ["Mitochondria"]
        
        if settings.get('includeImages', True):
            fallback_card["imageUrl"] = "https://via.placeholder.com/400x300/4f46e5/ffffff?text=Mitochondria+Diagram"
        
        if settings.get('includeVideoLinks', True):
            fallback_card["videoLinks"] = {
                "khanAcademy": "Search: Mitochondria Khan Academy",
                "youtube": "mitochondria cellular respiration explained"
            }
        
        return [fallback_card]

# Create global instance
enhanced_generator = EnhancedCardGenerator()

def generate_cards_from_notes(notes: str, settings: Dict = None, quality: str = "fast") -> List[Dict]:
    """Wrapper function to maintain backward compatibility with input-only approach."""
    if settings is None:
        settings = {
            'includeImages': True,
            'includeVideoLinks': True,
            'useHierarchicalTags': True,
            'useFillInTheBlank': True,
            'useDarkTheme': True,
            'subject': 'Study Material',
            'difficultyLevel': 'intermediate',
            'cardCount': 20
        }
    
    # Extract URLs from text for backward compatibility
    from .parsers import extract_urls_from_text
    extracted_content = {
        'text': notes,
        'urls': extract_urls_from_text(notes),
        'images': []  # No images for text-only input
    }
    
    return enhanced_generator.generate_cards_from_notes(notes, settings, quality, extracted_content)