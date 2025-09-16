from typing import List, Dict, Optional, Tuple
import asyncio
import concurrent.futures
from .parsers import extract_content_with_metadata
from .enhanced_cardgen import EnhancedCardGenerator
import time

class MultiDocumentProcessor:
    """Service for processing multiple documents simultaneously."""
    
    def __init__(self):
        self.card_generator = EnhancedCardGenerator()
        self.max_concurrent_docs = 3  # Process max 3 docs at once
    
    async def process_multiple_documents(
        self,
        documents: List[Dict],  # [{'data': bytes, 'filename': str, 'content_type': str}]
        settings: Dict,
        quality: str = "fast"
    ) -> Dict:
        """Process multiple documents and combine results intelligently."""
        
        if len(documents) == 1:
            # Single document - use standard processing
            return await self._process_single_document(documents[0], settings, quality)
        
        print(f"Processing {len(documents)} documents in parallel...")
        
        # Extract content from all documents concurrently
        extraction_start = time.time()
        extracted_contents = await self._extract_all_documents_content(documents)
        extraction_time = time.time() - extraction_start
        
        print(f"Content extraction completed in {extraction_time:.1f} seconds")
        
        # Combine and analyze content
        combined_analysis = self._analyze_combined_content(extracted_contents)
        
        # Generate cards from combined content
        card_gen_start = time.time()
        all_cards = await self._generate_cards_from_multiple_sources(
            extracted_contents, settings, quality, combined_analysis
        )
        card_gen_time = time.time() - card_gen_start
        
        print(f"Card generation completed in {card_gen_time:.1f} seconds")
        
        # Post-process and organize results
        final_result = self._organize_multi_document_results(
            all_cards, extracted_contents, combined_analysis
        )
        
        return final_result
    
    async def _extract_all_documents_content(self, documents: List[Dict]) -> List[Dict]:
        """Extract content from all documents concurrently."""
        
        def extract_single_document(doc_info):
            """Extract content from a single document."""
            try:
                content = extract_content_with_metadata(
                    doc_info['data'],
                    doc_info['filename'],
                    doc_info.get('content_type')
                )
                return {
                    'filename': doc_info['filename'],
                    'content': content,
                    'size': len(doc_info['data']),
                    'success': True,
                    'error': None
                }
            except Exception as e:
                return {
                    'filename': doc_info['filename'],
                    'content': {'text': '', 'urls': [], 'images': []},
                    'size': len(doc_info['data']),
                    'success': False,
                    'error': str(e)
                }
        
        # Use ThreadPoolExecutor for I/O bound operations
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_concurrent_docs) as executor:
            loop = asyncio.get_event_loop()
            tasks = [
                loop.run_in_executor(executor, extract_single_document, doc)
                for doc in documents
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle any exceptions
        extracted_contents = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                extracted_contents.append({
                    'filename': documents[i]['filename'],
                    'content': {'text': '', 'urls': [], 'images': []},
                    'size': len(documents[i]['data']),
                    'success': False,
                    'error': str(result)
                })
            else:
                extracted_contents.append(result)
        
        return extracted_contents
    
    def _analyze_combined_content(self, extracted_contents: List[Dict]) -> Dict:
        """Analyze content across all documents to identify themes and relationships."""
        
        all_text = ""
        all_images = []
        all_urls = []
        document_stats = []
        
        for doc in extracted_contents:
            if doc['success']:
                content = doc['content']
                all_text += f"\n\n=== {doc['filename']} ===\n{content['text']}"
                all_images.extend(content.get('images', []))
                all_urls.extend(content.get('urls', []))
                
                document_stats.append({
                    'filename': doc['filename'],
                    'word_count': len(content['text'].split()),
                    'image_count': len(content.get('images', [])),
                    'url_count': len(content.get('urls', []))
                })
        
        # Identify common themes across documents
        common_themes = self._identify_common_themes(extracted_contents)
        
        # Calculate content distribution
        total_words = sum(stat['word_count'] for stat in document_stats)
        
        return {
            'combined_text': all_text,
            'combined_images': all_images,
            'combined_urls': list(set(all_urls)),  # Remove duplicates
            'document_stats': document_stats,
            'common_themes': common_themes,
            'total_documents': len(extracted_contents),
            'successful_extractions': sum(1 for doc in extracted_contents if doc['success']),
            'total_words': total_words,
            'total_images': len(all_images),
            'processing_strategy': self._determine_processing_strategy(document_stats)
        }
    
    def _identify_common_themes(self, extracted_contents: List[Dict]) -> List[Dict]:
        """Identify themes that appear across multiple documents."""
        
        # Simple keyword-based theme identification
        theme_keywords = {
            'anatomy': ['heart', 'liver', 'kidney', 'brain', 'muscle', 'bone', 'blood'],
            'biochemistry': ['protein', 'enzyme', 'DNA', 'RNA', 'metabolism', 'glucose'],
            'physics': ['force', 'energy', 'wave', 'electric', 'magnetic', 'momentum'],
            'chemistry': ['atom', 'molecule', 'reaction', 'bond', 'element', 'compound'],
            'biology': ['cell', 'organism', 'species', 'evolution', 'photosynthesis'],
            'mathematics': ['equation', 'function', 'derivative', 'integral', 'probability']
        }
        
        theme_counts = {}
        
        for theme, keywords in theme_keywords.items():
            count = 0
            documents_with_theme = []
            
            for doc in extracted_contents:
                if doc['success']:
                    text = doc['content']['text'].lower()
                    doc_has_theme = any(keyword in text for keyword in keywords)
                    if doc_has_theme:
                        count += 1
                        documents_with_theme.append(doc['filename'])
            
            if count > 1:  # Theme appears in multiple documents
                theme_counts[theme] = {
                    'count': count,
                    'documents': documents_with_theme,
                    'prevalence': count / len(extracted_contents)
                }
        
        # Sort themes by prevalence
        common_themes = [
            {'theme': theme, **data}
            for theme, data in sorted(theme_counts.items(), 
                                    key=lambda x: x[1]['prevalence'], reverse=True)
        ]
        
        return common_themes[:10]  # Top 10 themes
    
    def _determine_processing_strategy(self, document_stats: List[Dict]) -> str:
        """Determine the best strategy for processing multiple documents."""
        
        total_words = sum(stat['word_count'] for stat in document_stats)
        avg_doc_size = total_words / len(document_stats) if document_stats else 0
        
        if total_words > 100000:  # Very large corpus
            return "chunked_parallel"
        elif len(document_stats) > 5:  # Many documents
            return "batch_sequential"
        elif avg_doc_size > 20000:  # Large individual documents
            return "individual_chunked"
        else:
            return "standard_parallel"
    
    async def _generate_cards_from_multiple_sources(
        self,
        extracted_contents: List[Dict],
        settings: Dict,
        quality: str,
        combined_analysis: Dict
    ) -> List[Dict]:
        """Generate cards from multiple document sources."""
        
        strategy = combined_analysis['processing_strategy']
        
        if strategy == "chunked_parallel":
            return await self._process_chunked_parallel(extracted_contents, settings, quality)
        elif strategy == "batch_sequential":
            return await self._process_batch_sequential(extracted_contents, settings, quality)
        elif strategy == "individual_chunked":
            return await self._process_individual_chunked(extracted_contents, settings, quality)
        else:
            return await self._process_standard_parallel(extracted_contents, settings, quality)
    
    async def _process_standard_parallel(
        self,
        extracted_contents: List[Dict],
        settings: Dict,
        quality: str
    ) -> List[Dict]:
        """Standard parallel processing for moderate-sized documents."""
        
        def generate_cards_for_document(doc_data):
            if not doc_data['success']:
                return []
            
            try:
                cards = self.card_generator.generate_cards_from_notes(
                    doc_data['content']['text'],
                    settings,
                    quality,
                    doc_data['content']
                )
                
                # Add source document metadata
                for card in cards:
                    card['source_document'] = doc_data['filename']
                    card['multi_doc_processing'] = True
                
                return cards
            except Exception as e:
                print(f"Error generating cards for {doc_data['filename']}: {e}")
                return []
        
        # Process documents in parallel
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_concurrent_docs) as executor:
            loop = asyncio.get_event_loop()
            tasks = [
                loop.run_in_executor(executor, generate_cards_for_document, doc)
                for doc in extracted_contents
            ]
            
            card_batches = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Flatten and combine results
        all_cards = []
        for batch in card_batches:
            if isinstance(batch, list):
                all_cards.extend(batch)
        
        # Remove duplicates across documents
        deduplicated_cards = self._deduplicate_across_documents(all_cards)
        
        return deduplicated_cards
    
    async def _process_chunked_parallel(
        self,
        extracted_contents: List[Dict],
        settings: Dict,
        quality: str
    ) -> List[Dict]:
        """Process large document corpus using chunking."""
        
        # Combine all text and process as one large document with chunking
        combined_text = ""
        combined_images = []
        
        for doc in extracted_contents:
            if doc['success']:
                combined_text += f"\n\n=== FROM: {doc['filename']} ===\n"
                combined_text += doc['content']['text']
                combined_images.extend(doc['content'].get('images', []))
        
        combined_content = {
            'text': combined_text,
            'images': combined_images,
            'urls': []
        }
        
        cards = self.card_generator.generate_cards_from_notes(
            combined_text,
            settings,
            quality,
            combined_content
        )
        
        # Add multi-document metadata
        for card in cards:
            card['source_document'] = 'Combined from multiple documents'
            card['multi_doc_processing'] = True
        
        return cards
    
    async def _process_batch_sequential(
        self,
        extracted_contents: List[Dict],
        settings: Dict,
        quality: str
    ) -> List[Dict]:
        """Process many documents sequentially to manage memory."""
        
        all_cards = []
        
        for doc in extracted_contents:
            if doc['success']:
                try:
                    cards = self.card_generator.generate_cards_from_notes(
                        doc['content']['text'],
                        settings,
                        quality,
                        doc['content']
                    )
                    
                    for card in cards:
                        card['source_document'] = doc['filename']
                        card['multi_doc_processing'] = True
                    
                    all_cards.extend(cards)
                    print(f"Processed {doc['filename']}: {len(cards)} cards")
                    
                except Exception as e:
                    print(f"Error processing {doc['filename']}: {e}")
                    continue
        
        return self._deduplicate_across_documents(all_cards)
    
    async def _process_individual_chunked(
        self,
        extracted_contents: List[Dict],
        settings: Dict,
        quality: str
    ) -> List[Dict]:
        """Process large individual documents with chunking."""
        
        return await self._process_standard_parallel(extracted_contents, settings, quality)
    
    def _deduplicate_across_documents(self, cards: List[Dict]) -> List[Dict]:
        """Remove duplicate cards across different documents."""
        
        seen_questions = set()
        unique_cards = []
        
        for card in cards:
            # Create a normalized question key
            question_key = card.get('front', '').lower().strip()
            question_key = ' '.join(question_key.split())[:150]  # First 150 chars, normalized
            
            if question_key not in seen_questions and question_key:
                seen_questions.add(question_key)
                unique_cards.append(card)
        
        print(f"Deduplicated {len(cards)} cards down to {len(unique_cards)} unique cards")
        return unique_cards
    
    def _organize_multi_document_results(
        self,
        cards: List[Dict],
        extracted_contents: List[Dict],
        combined_analysis: Dict
    ) -> Dict:
        """Organize final results with metadata about multi-document processing."""
        
        # Group cards by source document
        cards_by_document = {}
        for card in cards:
            source = card.get('source_document', 'Unknown')
            if source not in cards_by_document:
                cards_by_document[source] = []
            cards_by_document[source].append(card)
        
        # Calculate success metrics
        successful_docs = [doc for doc in extracted_contents if doc['success']]
        failed_docs = [doc for doc in extracted_contents if not doc['success']]
        
        return {
            'cards': cards,
            'total_cards': len(cards),
            'cards_by_document': cards_by_document,
            'processing_summary': {
                'total_documents': len(extracted_contents),
                'successful_documents': len(successful_docs),
                'failed_documents': len(failed_docs),
                'processing_strategy': combined_analysis['processing_strategy'],
                'common_themes': combined_analysis['common_themes'],
                'total_words_processed': combined_analysis['total_words'],
                'total_images_found': combined_analysis['total_images']
            },
            'document_stats': combined_analysis['document_stats'],
            'failed_documents': [{'filename': doc['filename'], 'error': doc['error']} for doc in failed_docs] if failed_docs else []
        }
    
    async def _process_single_document(self, document: Dict, settings: Dict, quality: str) -> Dict:
        """Process a single document (fallback for single-doc case)."""
        
        content = extract_content_with_metadata(
            document['data'],
            document['filename'],
            document.get('content_type')
        )
        
        cards = self.card_generator.generate_cards_from_notes(
            content['text'],
            settings,
            quality,
            content
        )
        
        return {
            'cards': cards,
            'total_cards': len(cards),
            'processing_summary': {
                'total_documents': 1,
                'successful_documents': 1,
                'failed_documents': 0,
                'processing_strategy': 'single_document',
                'total_words_processed': len(content['text'].split()),
                'total_images_found': len(content.get('images', []))
            }
        }