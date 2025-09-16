import re
import requests
from typing import List, Dict, Optional, Tuple
import json
from urllib.parse import quote

class EducationalIntelligenceService:
    """Service for identifying and enhancing educational content with external resources."""
    
    def __init__(self):
        self.khan_academy_base = "https://www.khanacademy.org"
        self.educational_keywords = self._load_educational_keywords()
    
    def analyze_content_for_educational_topics(self, text: str) -> List[Dict]:
        """Identify educational topics and concepts in the text."""
        topics = []
        
        # Medical/MCAT topics
        medical_topics = self._extract_medical_topics(text)
        topics.extend(medical_topics)
        
        # Science topics
        science_topics = self._extract_science_topics(text)
        topics.extend(science_topics)
        
        # Math topics
        math_topics = self._extract_math_topics(text)
        topics.extend(math_topics)
        
        # Remove duplicates and rank by confidence
        unique_topics = self._deduplicate_and_rank_topics(topics)
        
        return unique_topics
    
    def enhance_cards_with_educational_links(self, cards: List[Dict], content_topics: List[Dict]) -> List[Dict]:
        """Add educational resource links to relevant cards."""
        enhanced_cards = []
        
        for card in cards:
            enhanced_card = card.copy()
            
            # Find relevant topics for this card
            card_text = f"{card.get('front', '')} {card.get('back', '')}"
            relevant_topics = self._find_relevant_topics(card_text, content_topics)
            
            if relevant_topics:
                # Get Khan Academy resources for top topics
                ka_resources = self._get_khan_academy_resources(relevant_topics[:2])  # Top 2 topics
                
                if ka_resources:
                    enhanced_card['educational_links'] = ka_resources
                    enhanced_card['has_educational_content'] = True
            
            enhanced_cards.append(enhanced_card)
        
        return enhanced_cards
    
    def _extract_medical_topics(self, text: str) -> List[Dict]:
        """Extract MCAT/medical topics from text."""
        medical_patterns = {
            'anatomy': [
                r'\b(heart|liver|kidney|brain|lung|muscle|bone|blood|nerve|cell)\b',
                r'\b(cardiovascular|respiratory|digestive|nervous|endocrine|immune)\s+system\b',
                r'\b(ventricle|atrium|aorta|vena cava|artery|vein|capillary)\b'
            ],
            'biochemistry': [
                r'\b(protein|enzyme|amino acid|DNA|RNA|ATP|glucose|metabolism)\b',
                r'\b(glycolysis|krebs cycle|electron transport|photosynthesis)\b',
                r'\b(peptide|carbohydrate|lipid|nucleotide|hormone)\b'
            ],
            'physiology': [
                r'\b(homeostasis|osmosis|diffusion|active transport)\b',
                r'\b(action potential|synapse|neurotransmitter)\b',
                r'\b(blood pressure|heart rate|breathing|digestion)\b'
            ],
            'organic_chemistry': [
                r'\b(alkane|alkene|alcohol|aldehyde|ketone|carboxylic acid)\b',
                r'\b(benzene|aromatic|functional group|stereochemistry)\b',
                r'\b(nucleophile|electrophile|substitution|elimination)\b'
            ]
        }
        
        topics = []
        for category, patterns in medical_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    topics.append({
                        'topic': match.group(0).lower(),
                        'category': category,
                        'confidence': 0.8,
                        'context': text[max(0, match.start()-50):match.end()+50]
                    })
        
        return topics
    
    def _extract_science_topics(self, text: str) -> List[Dict]:
        """Extract general science topics."""
        science_patterns = {
            'physics': [
                r'\b(force|energy|momentum|velocity|acceleration|mass)\b',
                r'\b(wave|frequency|amplitude|electromagnetic|optics)\b',
                r'\b(electric|magnetic|current|voltage|resistance)\b'
            ],
            'chemistry': [
                r'\b(atom|molecule|ion|electron|proton|neutron)\b',
                r'\b(element|compound|bond|reaction|catalyst|pH)\b',
                r'\b(periodic table|oxidation|reduction|solution)\b'
            ],
            'biology': [
                r'\b(cell|DNA|gene|evolution|species|organism)\b',
                r'\b(mitosis|meiosis|photosynthesis|respiration)\b',
                r'\b(ecosystem|biodiversity|natural selection)\b'
            ]
        }
        
        topics = []
        for category, patterns in science_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    topics.append({
                        'topic': match.group(0).lower(),
                        'category': category,
                        'confidence': 0.7,
                        'context': text[max(0, match.start()-50):match.end()+50]
                    })
        
        return topics
    
    def _extract_math_topics(self, text: str) -> List[Dict]:
        """Extract mathematics topics."""
        math_patterns = {
            'algebra': [
                r'\b(equation|variable|coefficient|polynomial|quadratic)\b',
                r'\b(linear|exponential|logarithm|function|graph)\b'
            ],
            'calculus': [
                r'\b(derivative|integral|limit|differential|rate of change)\b',
                r'\b(slope|tangent|area under curve|optimization)\b'
            ],
            'statistics': [
                r'\b(mean|median|mode|standard deviation|probability)\b',
                r'\b(hypothesis|correlation|regression|sample size)\b'
            ]
        }
        
        topics = []
        for category, patterns in math_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    topics.append({
                        'topic': match.group(0).lower(),
                        'category': category,
                        'confidence': 0.6,
                        'context': text[max(0, match.start()-50):match.end()+50]
                    })
        
        return topics
    
    def _deduplicate_and_rank_topics(self, topics: List[Dict]) -> List[Dict]:
        """Remove duplicates and rank topics by relevance."""
        topic_map = {}
        
        for topic in topics:
            key = f"{topic['category']}:{topic['topic']}"
            if key not in topic_map:
                topic_map[key] = topic
            else:
                # Keep the one with higher confidence
                if topic['confidence'] > topic_map[key]['confidence']:
                    topic_map[key] = topic
        
        # Sort by confidence and category priority
        category_priority = {
            'anatomy': 10, 'biochemistry': 9, 'physiology': 8,
            'organic_chemistry': 7, 'physics': 6, 'chemistry': 5,
            'biology': 4, 'algebra': 3, 'calculus': 2, 'statistics': 1
        }
        
        sorted_topics = sorted(
            topic_map.values(),
            key=lambda x: (category_priority.get(x['category'], 0), x['confidence']),
            reverse=True
        )
        
        return sorted_topics[:20]  # Top 20 topics
    
    def _find_relevant_topics(self, card_text: str, all_topics: List[Dict]) -> List[Dict]:
        """Find topics relevant to a specific card."""
        relevant = []
        card_text_lower = card_text.lower()
        
        for topic in all_topics:
            if topic['topic'] in card_text_lower:
                relevant.append(topic)
        
        return sorted(relevant, key=lambda x: x['confidence'], reverse=True)
    
    def _get_khan_academy_resources(self, topics: List[Dict]) -> List[Dict]:
        """Get Khan Academy resources for given topics."""
        resources = []
        
        # Khan Academy topic mapping
        ka_mapping = {
            'anatomy': 'health-and-medicine/human-anatomy-and-physiology',
            'biochemistry': 'science/biology/chemistry-of-life',
            'physiology': 'health-and-medicine/human-anatomy-and-physiology',
            'organic_chemistry': 'science/organic-chemistry',
            'physics': 'science/physics',
            'chemistry': 'science/chemistry',
            'biology': 'science/biology',
            'algebra': 'math/algebra',
            'calculus': 'math/calculus-1',
            'statistics': 'math/statistics-probability'
        }
        
        for topic in topics:
            category = topic['category']
            if category in ka_mapping:
                ka_path = ka_mapping[category]
                
                # Create educational resource
                resource = {
                    'title': f"Khan Academy: {category.replace('_', ' ').title()}",
                    'url': f"{self.khan_academy_base}/{ka_path}",
                    'description': f"Learn more about {topic['topic']} and {category.replace('_', ' ')}",
                    'provider': 'Khan Academy',
                    'topic': topic['topic'],
                    'category': category,
                    'confidence': topic['confidence']
                }
                resources.append(resource)
        
        # Add some general MCAT resources
        if any(t['category'] in ['anatomy', 'biochemistry', 'physiology'] for t in topics):
            resources.append({
                'title': 'Khan Academy: MCAT Biology',
                'url': f"{self.khan_academy_base}/test-prep/mcat/biomolecules",
                'description': 'Comprehensive MCAT biology preparation',
                'provider': 'Khan Academy',
                'topic': 'mcat_biology',
                'category': 'mcat_prep',
                'confidence': 0.9
            })
        
        return resources[:3]  # Top 3 resources
    
    def _load_educational_keywords(self) -> Dict:
        """Load comprehensive educational keyword dictionary."""
        return {
            'high_priority': [
                'anatomy', 'physiology', 'biochemistry', 'organic chemistry',
                'physics', 'biology', 'chemistry', 'mathematics', 'statistics'
            ],
            'medical_terms': [
                'cardiovascular', 'respiratory', 'nervous', 'endocrine',
                'digestive', 'immune', 'muscular', 'skeletal'
            ],
            'science_concepts': [
                'evolution', 'photosynthesis', 'cellular respiration',
                'dna replication', 'protein synthesis', 'enzyme kinetics'
            ]
        }
    
    def generate_study_suggestions(self, topics: List[Dict]) -> List[Dict]:
        """Generate personalized study suggestions based on identified topics."""
        suggestions = []
        
        # Group topics by category
        category_topics = {}
        for topic in topics:
            category = topic['category']
            if category not in category_topics:
                category_topics[category] = []
            category_topics[category].append(topic)
        
        # Generate suggestions for each category
        for category, category_topics_list in category_topics.items():
            if len(category_topics_list) >= 3:  # Focus on categories with multiple topics
                suggestion = {
                    'category': category,
                    'priority': 'high',
                    'suggestion': f"Focus on {category.replace('_', ' ')} - multiple concepts identified",
                    'topics': [t['topic'] for t in category_topics_list],
                    'estimated_study_time': len(category_topics_list) * 15,  # 15 min per topic
                    'khan_academy_path': self._get_khan_academy_path(category)
                }
                suggestions.append(suggestion)
        
        return sorted(suggestions, key=lambda x: len(x['topics']), reverse=True)
    
    def _get_khan_academy_path(self, category: str) -> str:
        """Get Khan Academy URL path for a category."""
        paths = {
            'anatomy': 'health-and-medicine/human-anatomy-and-physiology',
            'biochemistry': 'science/biology/chemistry-of-life',
            'physiology': 'health-and-medicine/human-anatomy-and-physiology',
            'organic_chemistry': 'science/organic-chemistry',
            'physics': 'science/physics',
            'chemistry': 'science/chemistry',
            'biology': 'science/biology',
            'algebra': 'math/algebra',
            'calculus': 'math/calculus-1',
            'statistics': 'math/statistics-probability'
        }
        return paths.get(category, 'science')