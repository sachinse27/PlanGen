import json
import re
from typing import List, Dict, Optional
from .llm_service import LLMService
from .visual_enhancement_service import visual_service
from .document_chunker import DocumentChunker
from .educational_intelligence import EducationalIntelligenceService
import requests

class EnhancedCardGenerator:
    def __init__(self):
        self.llm = LLMService()
        self.chunker = DocumentChunker()
        self.edu_intelligence = EducationalIntelligenceService()
    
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
        
        # Fast processing mode - skip heavy features for now
        print("Fast processing mode enabled for performance")
        
        # Always use fast standard processing - disable chunking for performance
        # Only use chunking for extremely large documents (>500k chars)
        if len(notes) > 500000:  # 500k chars threshold - very rare
            cards = self._generate_cards_with_chunking(notes, settings, quality)
        else:
            # Standard processing for most documents (fast mode)
            cards = self._generate_cards_standard(notes, settings, quality)
        
        return cards
    
    def _generate_cards_standard(self, notes: str, settings: Dict, quality: str) -> List[Dict]:
        """Standard card generation for smaller documents."""
        # Build enhanced prompt based on settings
        prompt = self._build_enhanced_prompt(notes, settings)
        
        mode = "small" if quality == "fast" else "main"
        res = self.llm.call(prompt, mode=mode)
        
        try:
            cards_data = self._parse_llm_response(res.text)
            enhanced_cards = []
            
            # Process cards with smart percentage-based enhancement
            total_cards = len(cards_data)
            for idx, card_data in enumerate(cards_data):
                enhanced_card = self._enhance_card_with_extracted_content(
                    card_data, settings, card_index=idx, total_cards=total_cards
                )
                enhanced_cards.append(enhanced_card)
            
            return enhanced_cards
            
        except Exception as e:
            print(f"Standard card generation error: {e}")
            # Fallback with enhanced features
            return self._create_fallback_cards(settings)
    
    def _generate_cards_with_chunking(self, notes: str, settings: Dict, quality: str) -> List[Dict]:
        """Generate cards from large documents using intelligent chunking."""
        print(f"Large document detected ({len(notes)} chars), using smart chunking...")
        
        # Split document into intelligent chunks
        chunks = self.chunker.chunk_document(notes, preserve_structure=True)
        chunk_summary = self.chunker.get_chunk_summary(chunks)
        
        print(f"Document split into {chunk_summary['total_chunks']} chunks")
        print(f"Estimated processing time: {chunk_summary['estimated_processing_time_minutes']:.1f} minutes")
        
        all_cards = []
        
        # Process each chunk
        for i, chunk in enumerate(chunks):
            print(f"Processing chunk {i+1}/{len(chunks)} ({chunk['word_count']} words)...")
            
            try:
                # Generate cards for this chunk
                chunk_cards = self._generate_cards_standard(chunk['text'], settings, quality)
                
                # Add chunk metadata to cards
                for card in chunk_cards:
                    card['chunk_index'] = i
                    card['chunk_type'] = chunk['section_type']
                    card['source_section'] = f"Section {i+1} of {len(chunks)}"
                
                all_cards.extend(chunk_cards)
                
            except Exception as e:
                print(f"Error processing chunk {i+1}: {e}")
                continue
        
        # Post-process to remove duplicates and merge similar cards
        deduplicated_cards = self._deduplicate_cards(all_cards)
        
        print(f"Generated {len(deduplicated_cards)} cards from {len(chunks)} chunks")
        return deduplicated_cards
    
    def _deduplicate_cards(self, cards: List[Dict]) -> List[Dict]:
        """Remove duplicate cards and merge similar ones."""
        if not cards:
            return cards
        
        # Simple deduplication based on question similarity
        unique_cards = []
        seen_questions = set()
        
        for card in cards:
            question_key = card.get('front', '').lower().strip()[:100]  # First 100 chars
            
            if question_key not in seen_questions:
                seen_questions.add(question_key)
                unique_cards.append(card)
        
        return unique_cards
    
    def _build_enhanced_prompt(self, notes: str, settings: Dict) -> str:
        """Build an advanced prompt based on user settings with strict input-only constraints."""
        
        base_prompt = f"""You are an expert flashcard generator. Create {settings.get('cardCount', 5)} high-quality flashcards from the provided content.

CRITICAL QUALITY RULES:
- NEVER make the answer just a rewording of the question
- Questions must be clear and specific
- Answers must provide actual information, definitions, or explanations
- Answers should be complete sentences that stand alone
- Each card must test understanding of a distinct concept

GOOD CARD EXAMPLES:
Front: "What is the main function of mitochondria?"
Back: "Mitochondria produce ATP (energy) for the cell through cellular respiration."

Front: "How does photosynthesis benefit plants?"
Back: "Photosynthesis allows plants to convert sunlight, CO2, and water into glucose for energy and oxygen as a byproduct."

BAD CARDS (NEVER DO THIS):
Front: "What is the main function of mitochondria?"
Back: "The main function of mitochondria."

Front: "What does photosynthesis do?"
Back: "Photosynthesis does things for plants."

REQUIREMENT: Each answer must explain WHY, HOW, or WHAT in detail using the source material.

Generate exactly {settings.get('cardCount', 5)} cards using ONLY information from the input below."""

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
{notes}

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
    
    def _enhance_card_with_extracted_content(self, card_data: Dict, settings: Dict, card_index: int = 0, total_cards: int = 1) -> Dict:
        """Enhance a single card with smart percentage-based image and URL inclusion."""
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
        
        # SMART IMAGE PERCENTAGE SYSTEM
        # User can set imagePercentage (default 30% = 30% of cards will have images)
        image_percentage = settings.get('imagePercentage', 30)  # Default 30%
        min_images = 2  # Minimum 2 images per deck
        
        # Calculate how many cards should have images
        target_image_count = max(min_images, int(total_cards * image_percentage / 100))
        
        # Determine if this card should have an image
        should_have_image = card_index < target_image_count
        
        if settings.get('includeImages', True) and should_have_image:
            extracted_images = self.extracted_content.get('images', [])
            if extracted_images:
                # Select best image for this card (rotate through available images)
                image_index = card_index % len(extracted_images)
                selected_image = extracted_images[image_index]
                enhanced_card["imageUrl"] = selected_image['data_url']
                enhanced_card["imagePrompt"] = selected_image.get('description', f'Figure {card_index + 1}')
                enhanced_card["hasImage"] = True
                print(f"Card {card_index} includes image (within {image_percentage}% quota)")
            else:
                # Generate a placeholder or use AI image if no extracted images
                enhanced_card["imagePrompt"] = f"Visual aid for: {card_data.get('front', '')[:50]}"
                enhanced_card["hasImage"] = False
        
        # ALWAYS include URLs and references for educational value
        extracted_urls = self.extracted_content.get('urls', [])
        
        # Categorize URLs from document
        video_urls = [url for url in extracted_urls if 'youtube.com' in url or 'youtu.be' in url]
        educational_urls = [url for url in extracted_urls if any(edu in url for edu in 
                          ['khanacademy.org', 'coursera.org', 'edx.org', 'mit.edu', 'stanford.edu'])]
        reference_urls = [url for url in extracted_urls if url not in video_urls + educational_urls][:3]  # Top 3 other URLs
        
        # ALWAYS generate educational links and video suggestions based on card content
        topic = card_data.get("front", "").strip()
        
        # Generate high-quality educational resources for every card
        enhanced_educational_links = self._generate_educational_links(topic)
        enhanced_video_links = self._generate_video_links(topic)
        
        # Combine extracted URLs with generated educational resources
        all_video_links = video_urls[:1] + enhanced_video_links[:1]  # Max 1 from each
        all_educational_links = educational_urls[:1] + enhanced_educational_links[:1]  # Max 1 from each
        
        enhanced_card["references"] = {
            "videoLinks": all_video_links[:2],  # Max 2 total video links
            "educationalLinks": all_educational_links[:2],  # Max 2 total educational links
            "documentReferences": reference_urls,  # Other references from document
            "suggestedSearches": self._suggest_educational_content(topic)
        }
        
        return enhanced_card
    
    def _generate_educational_links(self, topic: str) -> List[str]:
        """Generate actual educational URLs based on the topic."""
        topic_clean = re.sub(r'[^a-zA-Z0-9\s]', '', topic).strip().replace(' ', '%20')
        
        # Generate real educational URLs that users can click
        educational_links = []
        
        # Khan Academy search URL
        if topic_clean:
            educational_links.append(f"https://www.khanacademy.org/search?query={topic_clean}")
        
        # Coursera search URL  
        if topic_clean:
            educational_links.append(f"https://www.coursera.org/search?query={topic_clean}")
            
        return educational_links[:2]  # Return max 2 links

    def _generate_video_links(self, topic: str) -> List[str]:
        """Generate actual video URLs based on the topic."""
        topic_clean = re.sub(r'[^a-zA-Z0-9\s]', '', topic).strip().replace(' ', '+')
        
        video_links = []
        
        # YouTube search URL for educational content
        if topic_clean:
            video_links.append(f"https://www.youtube.com/results?search_query={topic_clean}+tutorial")
            
        return video_links[:1]  # Return max 1 video link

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