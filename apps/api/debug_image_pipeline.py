#!/usr/bin/env python3
"""
Debug the image selection pipeline to understand why images aren't showing up.
"""

import sys
import os
sys.path.append('/Users/testuser/Desktop/Personal/Python Projects/plangen_sqlite/apps/api')

from app.mildown_quality_cardgen import MildownQualityCardGenerator

def debug_image_pipeline():
    """Debug each step of the image selection pipeline."""
    
    print("🔍 Debugging Image Selection Pipeline")
    print("=" * 60)
    
    generator = MildownQualityCardGenerator()
    
    # Mock card data that should get images
    test_cards = [
        {"front": "The {{c1::heart}} has four chambers", "back": "The heart pumps blood"},
        {"front": "The {{c1::brain}} controls body functions", "back": "Brain anatomy is complex"},
        {"front": "{{c1::Mitochondria}} produce ATP", "back": "Cellular powerhouse"},
        {"front": "The {{c1::hypothalamus}} regulates temperature", "back": "Brain region function"}
    ]
    
    # Mock quality images
    quality_images = [
        {
            'description': 'Diagram of human heart anatomy showing four chambers',
            'data_url': 'data:image/jpeg;base64,fake_heart_data',
            'quality_score': 0.9,
            'width': 800,
            'height': 600
        },
        {
            'description': 'Detailed anatomical diagram of human brain regions',
            'data_url': 'data:image/jpeg;base64,fake_brain_data',
            'quality_score': 0.85,
            'width': 900,
            'height': 700
        },
        {
            'description': 'Mitochondria structure diagram showing membranes',
            'data_url': 'data:image/jpeg;base64,fake_mito_data',
            'quality_score': 0.88,
            'width': 700,
            'height': 500
        }
    ]
    
    print(f"🧪 Testing {len(test_cards)} cards with {len(quality_images)} quality images")
    print()
    
    for i, card in enumerate(test_cards):
        print(f"--- Card {i+1}: {card['front'][:50]}... ---")
        
        # Step 1: Check if card should have image
        combined_text = f"{card['front']} {card['back']}".lower()
        should_have_image = generator._should_have_image(combined_text)
        print(f"Step 1 - Should have image: {should_have_image}")
        print(f"         Combined text: {combined_text}")
        
        if should_have_image:
            # Step 2: Check quality images filtering
            quality_check = [generator._is_quality_image(img) for img in quality_images]
            print(f"Step 2 - Quality images pass: {quality_check}")
            
            # Step 3: Test image selection
            selected_image = generator._select_best_image(quality_images, combined_text, i)
            print(f"Step 3 - Selected image: {selected_image['description'] if selected_image else 'None'}")
            
            if selected_image:
                print(f"         ✅ SUCCESS: Image would be attached!")
            else:
                print(f"         ❌ FAILED: No image selected")
        else:
            print(f"         ❌ SKIPPED: Card deemed not suitable for images")
        
        print()

def debug_visual_keywords():
    """Debug the visual keyword matching."""
    
    print("🔍 Debugging Visual Keyword Matching")
    print("=" * 60)
    
    generator = MildownQualityCardGenerator()
    
    test_texts = [
        "The heart has four chambers",
        "The brain controls body functions", 
        "Mitochondria produce ATP",
        "The hypothalamus regulates temperature",
        "DNA contains genetic information",
        "Photosynthesis occurs in chloroplasts"
    ]
    
    for text in test_texts:
        should_have = generator._should_have_image(text.lower())
        print(f"Text: '{text}'")
        print(f"Should have image: {should_have}")
        
        # Check which keywords match
        visual_keywords = [
            'anatomy', 'structure', 'organ', 'cell', 'tissue', 'diagram', 'system',
            'muscle', 'bone', 'brain', 'heart', 'lung', 'kidney', 'liver',
            'chromosome', 'dna', 'rna', 'protein', 'enzyme', 'molecule'
        ]
        
        matches = [kw for kw in visual_keywords if kw in text.lower()]
        print(f"Matched keywords: {matches}")
        print()

if __name__ == "__main__":
    debug_visual_keywords()
    print()
    debug_image_pipeline()
    print("🏁 Debug complete!")