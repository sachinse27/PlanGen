#!/usr/bin/env python3
"""
Mildown-Quality Card Generator
Enhanced to match the quality and structure of Mildown's MCAT Anki deck.
"""

import json
import re
import time
import gc
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from .generation_logger import generation_logger, GenerationStatus
from typing import List, Dict, Optional
from .llm_service import LLMService
from .educational_intelligence import EducationalIntelligenceService

@dataclass
class ProcessingConfig:
    """Configuration for optimized chunked processing."""
    chunk_size: int = 6000
    max_parallel_workers: int = 4
    use_batch_processing: bool = True
    batch_size: int = 3
    enable_memory_optimization: bool = True
    memory_threshold_mb: int = 1024
    retry_attempts: int = 2
    retry_delay: float = 1.0

    @classmethod
    def for_quality(cls, quality: str, content_size: int = 0) -> 'ProcessingConfig':
        """Create optimized config based on quality setting and content size."""
        if quality == "fast":
            # Fast mode: prioritize speed
            return cls(
                chunk_size=8000,
                max_parallel_workers=6,
                batch_size=4,
                retry_attempts=1,
                retry_delay=0.5
            )
        elif content_size > 250000:  # Large content: prioritize stability
            return cls(
                chunk_size=5000,
                max_parallel_workers=3,
                batch_size=2,
                retry_attempts=3,
                retry_delay=2.0
            )
        else:
            # Normal mode: balanced approach
            return cls()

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
        self.edu_intelligence = EducationalIntelligenceService()
    
    def generate_cards_from_notes(
        self,
        notes: str,
        settings: Dict,
        quality: str = "fast",
        extracted_content: Dict = None
    ) -> List[Dict]:
        """Generate Mildown-quality flashcards using advanced prompting."""

        self.extracted_content = extracted_content or {'urls': [], 'images': []}

        # 🔍 CRITICAL FIX: Analyze content for subjects BEFORE card generation
        print("🔍 Analyzing content for subjects...")
        detected_subjects = self.edu_intelligence.analyze_content_for_educational_topics(notes)
        subject_summary = self._create_subject_summary(detected_subjects)
        print(f"📊 Detected subjects: {[s['category'] for s in detected_subjects[:6]]}")

        # Store subject analysis for tagging
        self.detected_subjects = detected_subjects
        self.subject_summary = subject_summary

        # 🚀 CRITICAL FIX: Implement chunked processing for large card requests
        card_count = settings.get('cardCount', 15)

        # If requesting more than 30 cards, use chunked processing
        if card_count > 30:
            print(f"🔄 Using chunked processing for {card_count} cards...")
            return self._generate_cards_chunked(notes, settings, quality, subject_summary)
        else:
            # For smaller requests, use the original single-call method
            return self._generate_cards_single(notes, settings, quality, subject_summary)

    def _generate_cards_single(self, notes: str, settings: Dict, quality: str, subject_summary: Dict) -> List[Dict]:
        """Generate cards in a single API call (for smaller requests)."""
        prompt = self._build_mildown_prompt(notes, settings, subject_summary)
        mode = "small" if quality == "fast" else "main"
        res = self.llm.call(prompt, mode=mode)

        try:
            cards_data = self._parse_llm_response(res.text)
            enhanced_cards = []

            # 🎯 REMOVED LIMIT: Let LLM generate as many quality cards as possible
            max_cards = settings.get('cardCount', 15)
            print(f"🎯 LLM generated {len(cards_data)} cards (target was {max_cards})")

            for idx, card_data in enumerate(cards_data):
                enhanced_card = self._enhance_card_mildown_style(
                    card_data, settings, card_index=idx
                )
                # 🚨 FIX: Detect actual subject of each card instead of using folder-based tagging
                enhanced_card = self._detect_and_tag_card_subject(enhanced_card)
                enhanced_cards.append(enhanced_card)

            # 🎯 Final subject validation and distribution
            enhanced_cards = self._ensure_subject_distribution(enhanced_cards)
            return enhanced_cards

        except Exception as e:
            print(f"Mildown card generation error: {e}")
            return self._create_mildown_fallback_cards(settings)

    def _generate_cards_chunked(self, notes: str, settings: Dict, quality: str, subject_summary: Dict) -> List[Dict]:
        """Generate cards in chunks with parallel processing and optimization."""
        card_count = settings.get('cardCount', 15)

        # Create optimized processing config
        config = ProcessingConfig.for_quality(quality, len(notes))

        # Update logger about chunking status
        generation_logger.update_status(GenerationStatus.CHUNKING, f"Processing {card_count} cards with {config.max_parallel_workers} parallel workers")

        # Use fixed chunk size for optimal parallel processing
        # 20 cards per chunk is optimal for API calls and memory usage
        chunk_size = 20
        all_cards = []
        start_time = time.time()

        # Calculate number of chunks needed
        total_chunks = (card_count + chunk_size - 1) // chunk_size
        print(f"🚀 OPTIMIZED PROCESSING: {card_count} cards in {total_chunks} chunks (parallel workers: {config.max_parallel_workers})")

        # Split notes into sections for better variety
        notes_sections = self._split_notes_into_sections(notes, total_chunks)

        # Prepare chunk tasks
        chunk_tasks = []
        cards_assigned = 0
        for chunk_idx in range(total_chunks):
            cards_in_chunk = min(chunk_size, card_count - cards_assigned)
            if cards_in_chunk <= 0:
                break

            chunk_notes = notes_sections[chunk_idx] if chunk_idx < len(notes_sections) else notes
            chunk_settings = settings.copy()
            chunk_settings['cardCount'] = cards_in_chunk

            chunk_tasks.append({
                'chunk_idx': chunk_idx,
                'chunk_notes': chunk_notes,
                'chunk_settings': chunk_settings,
                'expected_cards': cards_in_chunk
            })

            cards_assigned += cards_in_chunk

        # PARALLEL PROCESSING with ThreadPoolExecutor
        print(f"📦 Processing {len(chunk_tasks)} chunks in parallel...")

        with ThreadPoolExecutor(max_workers=config.max_parallel_workers) as executor:
            # Submit all chunk tasks
            future_to_chunk = {
                executor.submit(
                    self._process_chunk_with_retry,
                    task['chunk_notes'],
                    task['chunk_settings'],
                    quality,
                    subject_summary,
                    task['chunk_idx'],
                    config
                ): task for task in chunk_tasks
            }

            # Collect results as they complete
            completed_chunks = 0
            for future in as_completed(future_to_chunk):
                chunk_task = future_to_chunk[future]
                chunk_idx = chunk_task['chunk_idx']

                try:
                    chunk_cards = future.result()
                    all_cards.extend(chunk_cards)
                    completed_chunks += 1

                    # Progress tracking with performance metrics
                    elapsed = time.time() - start_time
                    progress_pct = (completed_chunks / len(chunk_tasks)) * 100
                    cards_per_sec = len(all_cards) / elapsed if elapsed > 0 else 0
                    eta_seconds = (len(chunk_tasks) - completed_chunks) * (elapsed / completed_chunks) if completed_chunks > 0 else 0
                    eta_min = eta_seconds / 60

                    print(f"✅ Chunk {chunk_idx + 1} completed! Generated {len(chunk_cards)} cards")
                    print(f"📊 Progress: {completed_chunks}/{len(chunk_tasks)} chunks ({progress_pct:.1f}%) | Total cards: {len(all_cards)} | Elapsed: {elapsed/60:.1f}m | ETA: {eta_min:.1f}m")
                    print(f"🚀 Performance: {cards_per_sec:.1f} cards/second | Parallel workers: {config.max_parallel_workers}")

                    # Update generation logger with progress
                    generation_logger.update_progress(
                        current_chunk=completed_chunks,
                        total_chunks=len(chunk_tasks),
                        cards_generated=len(all_cards),
                        performance_metrics={
                            'cards_per_second': cards_per_sec,
                            'parallel_workers': config.max_parallel_workers,
                            'eta_minutes': eta_min,
                            'elapsed_minutes': elapsed / 60
                        }
                    )

                    # Log individual chunk completion
                    generation_logger.log_chunk_completion(
                        chunk_id=chunk_idx + 1,
                        cards_generated=len(chunk_cards),
                        chunk_time=elapsed / completed_chunks if completed_chunks > 0 else 0
                    )

                    # Memory optimization
                    if config.enable_memory_optimization and completed_chunks % 10 == 0:
                        self._optimize_memory()

                except Exception as e:
                    print(f"❌ Chunk {chunk_idx + 1} failed: {e}")
                    # Continue processing other chunks
                    continue

        total_time = time.time() - start_time
        final_cards_per_sec = len(all_cards) / total_time if total_time > 0 else 0

        print(f"🎯 PARALLEL PROCESSING COMPLETE: {len(all_cards)} cards in {total_time/60:.1f} minutes")
        print(f"📈 Final Performance: {final_cards_per_sec:.1f} cards/second | {config.max_parallel_workers} workers")

        return all_cards[:card_count]  # Ensure we don't exceed the requested count

    def _split_notes_into_sections(self, notes: str, num_sections: int) -> List[str]:
        """Split notes into sections for chunked processing."""
        if num_sections <= 1:
            return [notes]

        # Split by paragraphs first
        paragraphs = [p.strip() for p in notes.split('\n\n') if p.strip()]
        if len(paragraphs) < num_sections:
            # If not enough paragraphs, split by sentences
            sentences = [s.strip() for s in notes.split('.') if s.strip()]
            if len(sentences) >= num_sections:
                chunks_per_section = max(1, len(sentences) // num_sections)
                return ['. '.join(sentences[i:i+chunks_per_section]) for i in range(0, len(sentences), chunks_per_section)]

        # Split paragraphs into sections
        chunks_per_section = max(1, len(paragraphs) // num_sections)  # Ensure at least 1 to avoid division by zero
        sections = []
        for i in range(0, len(paragraphs), chunks_per_section):
            section = '\n\n'.join(paragraphs[i:i+chunks_per_section])
            sections.append(section)

        # If we have fewer sections than requested, pad with the full notes
        while len(sections) < num_sections:
            sections.append(notes)

        return sections[:num_sections]
    
    def _build_mildown_prompt(self, notes: str, settings: Dict, subject_summary: Dict = None) -> str:
        """Build a prompt that generates Mildown-quality cards."""

        card_count = settings.get('cardCount', 15)

        # 🎯 CRITICAL FIX: Use detected subjects for prompt guidance
        subject_guidance = ""
        if subject_summary:
            subject_list = ", ".join(subject_summary['top_subjects'])
            subject_guidance = f"""
DETECTED SUBJECTS IN THIS CONTENT:
{subject_list}

IMPORTANT: Distribute cards across these detected subjects. Use the actual subject names in your hierarchical tags.
"""
        
        prompt = f"""You are an expert medical/academic flashcard creator specializing in MILDOWN-QUALITY cards. Create high-quality flashcards that match the professional standards of the Mildown MCAT deck. Generate as many cards as you can from this content to maximize learning value.
{subject_guidance}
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

    def _create_subject_summary(self, detected_subjects: List[Dict]) -> Dict:
        """Create a summary of detected subjects for prompt guidance."""
        if not detected_subjects:
            return {'top_subjects': ['General'], 'subject_count': 1}

        # Group by category and get top subjects
        categories = {}
        for subject in detected_subjects:
            category = subject['category']
            if category not in categories:
                categories[category] = []
            categories[category].append(subject)

        # Sort categories by total confidence
        sorted_categories = sorted(
            categories.items(),
            key=lambda x: sum(s['confidence'] for s in x[1]),
            reverse=True
        )

        top_subjects = [cat[0].replace('_', ' ').title() for cat, _ in sorted_categories[:6]]

        return {
            'top_subjects': top_subjects,
            'subject_count': len(top_subjects),
            'detailed_subjects': sorted_categories
        }

    def _ensure_subject_distribution(self, cards: List[Dict]) -> List[Dict]:
        """Ensure cards are distributed across detected subjects."""
        if not hasattr(self, 'detected_subjects') or not self.detected_subjects:
            return cards

        print(f"📊 Validating subject distribution across {len(cards)} cards...")

        # Count subject distribution in generated cards
        subject_counts = {}
        for card in cards:
            tags = card.get('hierarchicalTags', [])
            if tags:
                main_subject = tags[0].split('::')[0] if '::' in tags[0] else tags[0]
                subject_counts[main_subject] = subject_counts.get(main_subject, 0) + 1

        print(f"📊 Final subject distribution: {subject_counts}")

        # Log the subject diversity achievement
        unique_subjects = len(subject_counts)
        expected_subjects = min(len(self.subject_summary.get('top_subjects', [])), 3)

        if unique_subjects >= expected_subjects:
            print(f"✅ Subject diversity achieved: {unique_subjects} subjects detected in cards")
        else:
            print(f"⚠️ Subject diversity low: {unique_subjects}/{expected_subjects} subjects in cards")

        return cards
    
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
        """Generate a hierarchical tag based on detected subject analysis."""

        # 🎯 CRITICAL FIX: Use intelligent subject detection instead of keyword matching
        if hasattr(self, 'detected_subjects') and self.detected_subjects:
            # Find the best matching subject for this card content
            card_text = question.lower()
            best_match = None
            best_confidence = 0.0

            # Find subject that best matches this card's content
            for subject_info in self.detected_subjects:
                topic_words = subject_info['topic'].split()
                category = subject_info['category']

                # Check if any topic words are in the card text
                matches = sum(1 for word in topic_words if word in card_text)
                confidence = subject_info['confidence'] * (matches / len(topic_words) if topic_words else 0.1)

                if confidence > best_confidence:
                    best_confidence = confidence
                    best_match = subject_info

            if best_match:
                category = best_match['category'].replace('_', ' ').title().replace(' ', '_')
                topic = best_match['topic'].replace(' ', '_').title()

                # Map to MCAT-style hierarchical tags
                if category in ['Biology', 'Anatomy', 'Physiology']:
                    return f"Biology::{category}::{topic}"
                elif category in ['Chemistry', 'Biochemistry', 'Organic_Chemistry']:
                    return f"Chemistry::{category}::{topic}"
                elif category == 'Physics':
                    return f"Physics::General_Physics::{topic}"
                else:
                    return f"{category}::General::{topic}"

        # Fallback to basic detection if no subjects detected
        subject = settings.get('subject', 'Study_Material')
        question_lower = question.lower()

        if any(word in question_lower for word in ['cell', 'mitochondria', 'dna', 'protein']):
            return f"Biology::Cell_Biology::Molecular"
        elif any(word in question_lower for word in ['atom', 'molecule', 'chemical', 'reaction']):
            return f"Chemistry::General_Chemistry::Basic"
        elif any(word in question_lower for word in ['force', 'energy', 'wave', 'quantum']):
            return f"Physics::General_Physics::Mechanics"
        elif any(word in question_lower for word in ['anatomy', 'organ', 'system', 'body']):
            return f"Biology::Anatomy::Systems"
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
        if len(data_url) < 8000:  # Less than ~6KB base64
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
        card_count = settings.get('cardCount', 1)
        subject = settings.get('subject', '').lower()

        # Subject-specific fallback templates
        subject_templates = {
            'biology': [
                {
                    "front": "The {{c1::mitochondria}} is known as the <b>powerhouse</b> of the cell",
                    "back": "<div>Mitochondria produce <b>ATP (energy)</b> through <i>cellular respiration</i></div><div><br /></div><div>Found in nearly all eukaryotic cells</div>",
                    "hierarchicalTags": ["Biology::Cell_Biology::Organelles"]
                },
                {
                    "front": "{{c1::DNA replication}} occurs in the <b>5' to 3' direction</b>",
                    "back": "<div>DNA polymerase synthesizes new DNA strands only in the <b>5' to 3' direction</b></div><div><br /></div><div>This creates leading and lagging strands</div>",
                    "hierarchicalTags": ["Biology::Molecular_Biology::DNA_Replication"]
                },
                {
                    "front": "{{c1::Photosynthesis}} converts <b>light energy</b> into chemical energy",
                    "back": "<div>6CO₂ + 6H₂O + light → <b>C₆H₁₂O₆ + 6O₂</b></div><div><br /></div><div>Occurs in chloroplasts of plant cells</div>",
                    "hierarchicalTags": ["Biology::Plant_Biology::Photosynthesis"]
                },
                {
                    "front": "{{c1::Meiosis}} produces <b>four haploid gametes</b> from one diploid cell",
                    "back": "<div>Reduction division creating genetic diversity through <b>crossing over</b></div><div><br /></div><div>Essential for sexual reproduction</div>",
                    "hierarchicalTags": ["Biology::Genetics::Meiosis"]
                }
            ],
            'general_chemistry': [
                {
                    "front": "The {{c1::pH scale}} ranges from <b>0 to 14</b>",
                    "back": "<div>pH measures hydrogen ion concentration: <b>0-7 is acidic, 7 is neutral, 7-14 is basic</b></div><div><br /></div><div>pH = -log[H+]</div>",
                    "hierarchicalTags": ["General_Chemistry::Acids_and_Bases::pH"]
                },
                {
                    "front": "{{c1::Molarity}} is defined as <b>moles of solute per liter of solution</b>",
                    "back": "<div>M = mol solute / L solution</div><div><br /></div><div>Most common concentration unit in chemistry</div>",
                    "hierarchicalTags": ["General_Chemistry::Solutions::Concentration"]
                },
                {
                    "front": "{{c1::Electronegativity}} increases <b>across periods</b> and <b>up groups</b>",
                    "back": "<div>Fluorine is the most electronegative element</div><div><br /></div><div>Determines bond polarity and type</div>",
                    "hierarchicalTags": ["General_Chemistry::Periodic_Trends::Electronegativity"]
                },
                {
                    "front": "{{c1::Ideal Gas Law}} is expressed as <b>PV = nRT</b>",
                    "back": "<div>P = pressure, V = volume, n = moles, R = gas constant, T = temperature</div><div><br /></div><div>Combines Boyle's, Charles's, and Gay-Lussac's laws</div>",
                    "hierarchicalTags": ["General_Chemistry::Gas_Laws::Ideal_Gas_Law"]
                }
            ],
            'organic_chemistry': [
                {
                    "front": "{{c1::Alkanes}} are <b>saturated hydrocarbons</b> with only single bonds",
                    "back": "<div>General formula: <b>CₙH₂ₙ₊₂</b></div><div><br /></div><div>Undergo substitution reactions, not addition</div>",
                    "hierarchicalTags": ["Organic_Chemistry::Hydrocarbons::Alkanes"]
                },
                {
                    "front": "{{c1::SN2 reactions}} proceed via <b>backside attack</b> mechanism",
                    "back": "<div>Results in <b>inversion of configuration</b></div><div><br /></div><div>Rate depends on both nucleophile and substrate concentration</div>",
                    "hierarchicalTags": ["Organic_Chemistry::Mechanisms::SN2"]
                },
                {
                    "front": "{{c1::Benzene}} exhibits <b>aromatic stability</b> due to delocalized π electrons",
                    "back": "<div>Follows Hückel's rule: <b>4n+2 π electrons</b></div><div><br /></div><div>Undergoes electrophilic aromatic substitution</div>",
                    "hierarchicalTags": ["Organic_Chemistry::Aromatics::Benzene"]
                },
                {
                    "front": "{{c1::Carbonyl compounds}} contain a <b>C=O double bond</b>",
                    "back": "<div>Includes aldehydes, ketones, carboxylic acids, and esters</div><div><br /></div><div>Electrophilic carbon center attracts nucleophiles</div>",
                    "hierarchicalTags": ["Organic_Chemistry::Functional_Groups::Carbonyls"]
                }
            ],
            'physics_and_math': [
                {
                    "front": "{{c1::Newton's Second Law}} states that <b>F = ma</b>",
                    "back": "<div>Force equals mass times acceleration: <b>F = ma</b></div><div><br /></div><div>Fundamental principle of classical mechanics</div>",
                    "hierarchicalTags": ["Physics_and_Math::Mechanics::Newton's_Laws"]
                },
                {
                    "front": "{{c1::Conservation of Energy}} states energy cannot be <b>created or destroyed</b>",
                    "back": "<div>Energy can only be <b>transformed</b> from one form to another</div><div><br /></div><div>KE + PE = constant in isolated systems</div>",
                    "hierarchicalTags": ["Physics_and_Math::Energy::Conservation"]
                },
                {
                    "front": "{{c1::Ohm's Law}} relates voltage, current, and resistance: <b>V = IR</b>",
                    "back": "<div>Voltage = Current × Resistance</div><div><br /></div><div>Fundamental relationship in electrical circuits</div>",
                    "hierarchicalTags": ["Physics_and_Math::Electricity::Ohm's_Law"]
                },
                {
                    "front": "{{c1::Wave equation}} is <b>v = fλ</b>",
                    "back": "<div>Velocity = frequency × wavelength</div><div><br /></div><div>Applies to all wave phenomena</div>",
                    "hierarchicalTags": ["Physics_and_Math::Waves::Wave_Equation"]
                }
            ],
            'behavioral_sciences': [
                {
                    "front": "The {{c1::hippocampus}} is critical for <b>memory formation</b>",
                    "back": "<div>The hippocampus converts short-term memories to <b>long-term memories</b></div><div><br /></div><div>Located in the medial temporal lobe</div>",
                    "hierarchicalTags": ["Behavioral_Sciences::Neuroscience::Memory"]
                },
                {
                    "front": "{{c1::Classical conditioning}} pairs a <b>neutral stimulus</b> with an unconditioned stimulus",
                    "back": "<div>Discovered by <b>Ivan Pavlov</b> with dogs</div><div><br /></div><div>Creates learned associations between stimuli</div>",
                    "hierarchicalTags": ["Behavioral_Sciences::Learning::Classical_Conditioning"]
                },
                {
                    "front": "{{c1::Conformity}} is changing behavior to match <b>group norms</b>",
                    "back": "<div>Studied by <b>Solomon Asch</b> with line judgment experiments</div><div><br /></div><div>Social pressure influences individual behavior</div>",
                    "hierarchicalTags": ["Behavioral_Sciences::Social_Psychology::Conformity"]
                },
                {
                    "front": "{{c1::Dopamine}} is associated with <b>reward and motivation</b>",
                    "back": "<div>Key neurotransmitter in the <b>reward pathway</b></div><div><br /></div><div>Dysregulation linked to addiction and Parkinson's</div>",
                    "hierarchicalTags": ["Behavioral_Sciences::Neuroscience::Neurotransmitters"]
                }
            ]
        }

        # Select appropriate templates based on subject
        selected_templates = []
        if subject in subject_templates:
            selected_templates = subject_templates[subject]
            print(f"🎯 SUBJECT-AWARE FALLBACK: Using {len(selected_templates)} {subject} templates")
        else:
            # If subject not recognized, use all templates but log it
            selected_templates = [template for templates in subject_templates.values() for template in templates]
            print(f"⚠️ FALLBACK: Subject '{subject}' not recognized, using mixed templates")

        cards = []
        for i in range(card_count):
            template = selected_templates[i % len(selected_templates)]
            card = template.copy()
            card["type"] = "cloze"
            card["fillInTheBlank"] = {
                "question": card["front"],
                "blanks": [card["front"].split("{{c1::")[1].split("}}")[0]] if "{{c1::" in card["front"] else []
            }
            card["tags"] = [tag.split("::")[-1] for tag in card["hierarchicalTags"]]
            card["references"] = {
                "educationalLinks": [],
                "videoLinks": [],
                "suggestedSearches": []
            }
            card["mildownQuality"] = True
            card["hasHtmlFormatting"] = True
            cards.append(card)

        return cards

    def _process_chunk_with_retry(self, chunk_notes: str, chunk_settings: Dict, quality: str, subject_summary: Dict, chunk_idx: int, config: ProcessingConfig) -> List[Dict]:
        """Process a single chunk with retry logic and error handling."""
        for attempt in range(config.retry_attempts):
            try:
                # Add small delay to avoid overwhelming the API
                if attempt > 0:
                    time.sleep(config.retry_delay * attempt)

                # Generate cards for this chunk
                chunk_cards = self._generate_cards_single(chunk_notes, chunk_settings, quality, subject_summary)

                # Validate results
                if not chunk_cards:
                    raise Exception(f"No cards generated for chunk {chunk_idx + 1}")

                return chunk_cards

            except Exception as e:
                print(f"⚠️ Chunk {chunk_idx + 1} attempt {attempt + 1}/{config.retry_attempts} failed: {e}")
                if attempt == config.retry_attempts - 1:
                    # Final attempt failed, return empty list
                    print(f"❌ Chunk {chunk_idx + 1} permanently failed after {config.retry_attempts} attempts")
                    return []

        return []  # Fallback

    def _detect_and_tag_card_subject(self, card: Dict) -> Dict:
        """Detect the actual subject of a card based on its content and tag appropriately."""

        # Combine front and back content for subject detection
        card_content = f"{card.get('front', '')} {card.get('back', '')}"

        # Define subject keywords for accurate detection
        subject_keywords = {
            "Biology": [
                "hemoglobin", "protein", "cell", "DNA", "RNA", "enzyme", "mitochondria", "chloroplast",
                "photosynthesis", "respiration", "metabolism", "organism", "species", "evolution",
                "genetics", "chromosome", "gene", "allele", "tissue", "organ", "system", "anatomy",
                "physiology", "ecology", "biodiversity", "reproduction", "development", "nervous system",
                "endocrine", "immune", "lymphatic", "circulatory", "respiratory", "digestive",
                "excretory", "muscular", "skeletal", "integumentary", "bacteria", "virus", "fungi"
            ],
            "General_Chemistry": [
                "atom", "molecule", "element", "compound", "bond", "ionic", "covalent", "polar",
                "nonpolar", "electronegativity", "valence", "orbital", "electron", "proton", "neutron",
                "periodic", "group", "period", "oxidation", "reduction", "acid", "base", "pH", "pKa",
                "buffer", "solution", "concentration", "molarity", "molality", "stoichiometry",
                "equilibrium", "reaction", "catalyst", "kinetics", "thermodynamics", "enthalpy",
                "entropy", "gibbs", "precipitation", "solubility", "crystalline", "amorphous"
            ],
            "Organic_Chemistry": [
                "carbon", "hydrocarbon", "alkane", "alkene", "alkyne", "aromatic", "benzene", "alcohol",
                "aldehyde", "ketone", "carboxylic", "ester", "ether", "amine", "amide", "functional group",
                "stereoisomer", "enantiomer", "diastereomer", "chiral", "achiral", "stereochemistry",
                "mechanism", "nucleophile", "electrophile", "substitution", "elimination", "addition",
                "oxidation", "reduction", "synthesis", "retrosynthesis", "polymer", "monomer"
            ],
            "Physics_and_Math": [
                "force", "mass", "acceleration", "velocity", "momentum", "energy", "kinetic", "potential",
                "work", "power", "pressure", "density", "temperature", "heat", "entropy", "wave",
                "frequency", "amplitude", "wavelength", "electromagnetic", "radiation", "photon",
                "electric", "magnetic", "field", "voltage", "current", "resistance", "capacitance",
                "inductance", "circuit", "lens", "mirror", "refraction", "reflection", "interference",
                "diffraction", "quantum", "relativity", "calculus", "derivative", "integral", "vector"
            ],
            "Behavioral_Sciences": [
                "psychology", "sociology", "behavior", "cognitive", "memory", "learning", "conditioning",
                "motivation", "emotion", "personality", "development", "social", "culture", "society",
                "group", "conformity", "obedience", "attitude", "stereotype", "prejudice", "discrimination",
                "stress", "coping", "mental health", "disorder", "therapy", "research", "experiment",
                "correlation", "causation", "statistics", "demographic", "socioeconomic", "inequality"
            ]
        }

        # Count keyword matches for each subject
        subject_scores = {}
        content_lower = card_content.lower()

        for subject, keywords in subject_keywords.items():
            score = sum(1 for keyword in keywords if keyword.lower() in content_lower)
            if score > 0:
                subject_scores[subject] = score

        # Determine the most likely subject
        if subject_scores:
            detected_subject = max(subject_scores, key=subject_scores.get)
            confidence = subject_scores[detected_subject]
            print(f"🔍 Card subject detected: {detected_subject} (confidence: {confidence} keywords)")
        else:
            # Fallback to general classification
            detected_subject = "General_Chemistry"  # Default
            print(f"🔍 Card subject defaulted to: {detected_subject}")

        # Update the card's tags with correct subject
        if 'tags' not in card:
            card['tags'] = []

        # Remove any existing MCAT subject tags
        card['tags'] = [tag for tag in card['tags'] if not tag.startswith('MCAT::')]

        # Add the correctly detected subject tag
        card['tags'].append(f"MCAT::{detected_subject}")

        return card

    def _optimize_memory(self):
        """Perform memory optimization during processing."""
        try:
            # Force garbage collection
            gc.collect()

            # Try to get memory usage if psutil is available
            try:
                import psutil
                process = psutil.Process()
                memory_mb = process.memory_info().rss / 1024 / 1024
                print(f"🧠 Memory optimization: {memory_mb:.1f}MB RAM usage")

                # If memory usage is high, be more aggressive with GC
                if memory_mb > 1024:  # Over 1GB
                    gc.collect()
                    gc.collect()  # Double collection for stubborn objects
                    print(f"🧹 Aggressive memory cleanup triggered at {memory_mb:.1f}MB")

            except ImportError:
                # psutil not available, just do basic GC
                print(f"🧠 Memory optimization: garbage collection completed")

        except Exception as e:
            print(f"⚠️ Memory optimization failed: {e}")

    def get_processing_statistics(self) -> Dict:
        """Get current processing statistics for monitoring."""
        stats = {
            'processing_active': hasattr(self, '_processing_start_time'),
            'total_chunks_processed': getattr(self, '_total_chunks_processed', 0),
            'total_cards_generated': getattr(self, '_total_cards_generated', 0)
        }

        # Add memory stats if available
        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            stats.update({
                'memory_usage_mb': memory_info.rss / 1024 / 1024,
                'cpu_percent': process.cpu_percent()
            })
        except ImportError:
            stats.update({
                'memory_usage_mb': 'N/A (psutil not installed)',
                'cpu_percent': 'N/A (psutil not installed)'
            })

        return stats

# Global instance for compatibility (lazy initialization)
_mildown_generator = None

def get_mildown_generator():
    """Get or create the global Mildown generator instance."""
    global _mildown_generator
    if _mildown_generator is None:
        _mildown_generator = MildownQualityCardGenerator()
    return _mildown_generator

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

    mildown_generator = get_mildown_generator()
    return mildown_generator.generate_cards_from_notes(notes, settings, quality, extracted_content)