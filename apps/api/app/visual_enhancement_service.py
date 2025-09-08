import requests
import json
import os
from typing import Dict, List, Optional
from urllib.parse import quote_plus
from .llm_service import LLMService

class VisualEnhancementService:
    def __init__(self):
        self.llm = LLMService()
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        
    def generate_image_with_dalle(self, prompt: str) -> Optional[str]:
        """Generate an image using OpenAI's DALL-E API."""
        if not self.openai_api_key:
            return None
            
        try:
            headers = {
                'Authorization': f'Bearer {self.openai_api_key}',
                'Content-Type': 'application/json'
            }
            
            # Simplify prompt for faster generation
            simplified_prompt = prompt[:100] if len(prompt) > 100 else prompt
            
            data = {
                'model': 'dall-e-2',  # Use DALL-E 2 for faster generation
                'prompt': f"Simple educational diagram: {simplified_prompt}",
                'size': '512x512',  # Smaller size for faster generation
                'n': 1
            }
            
            response = requests.post(
                'https://api.openai.com/v1/images/generations',
                headers=headers,
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['data'][0]['url']
                
        except Exception as e:
            print(f"DALL-E API error: {e}")
            
        return None
    
    def search_khan_academy_videos(self, topic: str) -> Optional[str]:
        """Search for Khan Academy videos on a specific topic."""
        try:
            # Use Khan Academy's search API or construct search URLs
            search_term = quote_plus(topic)
            
            # For now, construct a search URL - in production, you'd use their API
            khan_search_url = f"https://www.khanacademy.org/search?page_search_query={search_term}"
            
            # Try to find specific video URLs using web search
            video_url = self._find_khan_academy_video_url(topic)
            
            return video_url or khan_search_url
            
        except Exception as e:
            print(f"Khan Academy search error: {e}")
            return f"https://www.khanacademy.org/search?page_search_query={quote_plus(topic)}"
    
    def search_youtube_videos(self, topic: str) -> Optional[str]:
        """Search for educational YouTube videos on a specific topic."""
        try:
            # Use YouTube Data API v3 if available
            youtube_api_key = os.getenv('YOUTUBE_API_KEY')
            
            if youtube_api_key:
                return self._youtube_api_search(topic, youtube_api_key)
            else:
                # Fallback to YouTube search URL
                search_term = quote_plus(f"{topic} explained tutorial")
                return f"https://www.youtube.com/results?search_query={search_term}"
                
        except Exception as e:
            print(f"YouTube search error: {e}")
            search_term = quote_plus(f"{topic} explained tutorial")
            return f"https://www.youtube.com/results?search_query={search_term}"
    
    def _find_khan_academy_video_url(self, topic: str) -> Optional[str]:
        """Attempt to find specific Khan Academy video URLs."""
        # This would use web scraping or Khan Academy's API
        # For now, return a formatted search URL
        topic_keywords = {
            'photosynthesis': 'https://www.khanacademy.org/science/ap-biology/cellular-energetics/photosynthesis/v/photosynthesis-overview',
            'mitochondria': 'https://www.khanacademy.org/science/ap-biology/cellular-structure-and-function/tour-of-a-cell/v/mitochondria',
            'dna replication': 'https://www.khanacademy.org/science/ap-biology/gene-expression-and-regulation/dna-replication/v/dna-replication-overview',
            'cell cycle': 'https://www.khanacademy.org/science/ap-biology/cell-communication-and-cell-cycle/cell-cycle/v/phases-of-the-cell-cycle',
            'enzyme': 'https://www.khanacademy.org/science/ap-biology/cellular-energetics/enzyme-structure-and-catalysis/v/enzyme-introduction',
            'protein synthesis': 'https://www.khanacademy.org/science/ap-biology/gene-expression-and-regulation/translation/v/protein-synthesis',
        }
        
        topic_lower = topic.lower()
        for keyword, url in topic_keywords.items():
            if keyword in topic_lower:
                return url
        
        return None
    
    def _youtube_api_search(self, topic: str, api_key: str) -> Optional[str]:
        """Search YouTube using the official API."""
        try:
            url = "https://www.googleapis.com/youtube/v3/search"
            params = {
                'part': 'snippet',
                'q': f"{topic} explained tutorial educational",
                'type': 'video',
                'order': 'relevance',
                'maxResults': 1,
                'key': api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data['items']:
                    video_id = data['items'][0]['id']['videoId']
                    return f"https://www.youtube.com/watch?v={video_id}"
                    
        except Exception as e:
            print(f"YouTube API error: {e}")
            
        return None
    
    def generate_image_based_question(self, topic: str, content: str) -> Dict:
        """Generate an image-based flashcard question."""
        
        # Create an image prompt for the topic
        image_prompt = f"Educational diagram showing {topic}: {content[:200]}"
        
        # Generate image
        image_url = self.generate_image_with_dalle(image_prompt)
        
        # Create image-based question using LLM
        prompt = f"""
        Create an image-based flashcard question for the topic: {topic}
        Content context: {content[:500]}
        
        The question should be answerable by looking at an educational diagram about {topic}.
        Format your response as JSON:
        {{
            "front": "What does this diagram show about {topic}?",
            "back": "Detailed explanation of the visual elements and their significance",
            "imagePrompt": "{image_prompt}",
            "questionType": "image-based"
        }}
        """
        
        try:
            response = self.llm.call(prompt, mode="small")
            question_data = json.loads(response.text.strip())
            
            # Add the generated image URL
            if image_url:
                question_data["imageUrl"] = image_url
                
            return question_data
            
        except Exception as e:
            print(f"Image question generation error: {e}")
            return {
                "front": f"Describe the key components involved in {topic}",
                "back": f"Key components and processes in {topic} include: {content[:200]}",
                "imagePrompt": image_prompt,
                "imageUrl": image_url,
                "questionType": "image-based"
            }
    
    def enhance_card_with_visuals(self, card_data: Dict, topic_context: str) -> Dict:
        """Enhance a regular flashcard with visual elements."""
        
        enhanced_card = card_data.copy()
        topic = card_data.get('front', '')[:50]  # Use question as topic
        
        # Generate image if requested
        if card_data.get('needsImage', True):
            image_prompt = f"Scientific illustration of {topic}: {card_data.get('back', '')[:100]}"
            image_url = self.generate_image_with_dalle(image_prompt)
            if image_url:
                enhanced_card['imageUrl'] = image_url
                enhanced_card['imagePrompt'] = image_prompt
        
        # Add real video links
        khan_url = self.search_khan_academy_videos(topic)
        youtube_url = self.search_youtube_videos(topic)
        
        enhanced_card['videoLinks'] = {
            'khanAcademy': khan_url,
            'youtube': youtube_url
        }
        
        return enhanced_card
    
    def create_visual_learning_set(self, topic: str, content: str, count: int = 3) -> List[Dict]:
        """Create a set of visual learning cards for a topic."""
        
        visual_cards = []
        
        # Generate different types of visual cards
        card_types = [
            "diagram-analysis",
            "process-visualization", 
            "component-identification",
            "comparison-chart"
        ]
        
        for i in range(min(count, len(card_types))):
            card_type = card_types[i]
            
            if card_type == "diagram-analysis":
                card = self.generate_image_based_question(topic, content)
                card['visualType'] = 'diagram'
            elif card_type == "process-visualization":
                card = self._create_process_card(topic, content)
                card['visualType'] = 'process'
            elif card_type == "component-identification":
                card = self._create_identification_card(topic, content)
                card['visualType'] = 'identification'
            else:  # comparison-chart
                card = self._create_comparison_card(topic, content)
                card['visualType'] = 'comparison'
            
            visual_cards.append(card)
        
        return visual_cards
    
    def _create_process_card(self, topic: str, content: str) -> Dict:
        """Create a process-based visual card."""
        image_prompt = f"Step-by-step process diagram of {topic}"
        image_url = self.generate_image_with_dalle(image_prompt)
        
        return {
            "front": f"What are the main steps in the process of {topic}?",
            "back": f"The process involves sequential steps that can be visualized in the diagram",
            "imageUrl": image_url,
            "imagePrompt": image_prompt,
            "questionType": "process-based"
        }
    
    def _create_identification_card(self, topic: str, content: str) -> Dict:
        """Create a component identification card."""
        image_prompt = f"Labeled diagram showing components of {topic}"
        image_url = self.generate_image_with_dalle(image_prompt)
        
        return {
            "front": f"Identify the key components shown in this {topic} diagram",
            "back": f"The diagram shows the essential parts and their relationships in {topic}",
            "imageUrl": image_url,
            "imagePrompt": image_prompt,
            "questionType": "identification"
        }
    
    def _create_comparison_card(self, topic: str, content: str) -> Dict:
        """Create a comparison-based visual card."""
        image_prompt = f"Comparison chart or diagram contrasting different aspects of {topic}"
        image_url = self.generate_image_with_dalle(image_prompt)
        
        return {
            "front": f"Compare and contrast the different aspects shown in this {topic} diagram",
            "back": f"The comparison highlights similarities and differences in {topic}",
            "imageUrl": image_url,
            "imagePrompt": image_prompt,
            "questionType": "comparison"
        }

# Global service instance
visual_service = VisualEnhancementService()