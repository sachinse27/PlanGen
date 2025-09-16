#!/usr/bin/env python3

"""
Final verification test: Confirm the system prevents cross-subject image contamination
This test specifically validates the periodic table on occipital lobe issue is resolved.
"""

import sys
import os

# Add the current directory to the path so we can import app modules
sys.path.insert(0, os.path.dirname(__file__))

from app.mildown_quality_cardgen import MildownQualityCardGenerator
from app.llm_service import LLMService

def test_cross_subject_prevention():
    """Test that AI evaluation prevents cross-subject contamination"""
    print("🔬 Final Cross-Subject Contamination Prevention Test")
    print("=" * 60)
    
    # Initialize the generator
    generator = MildownQualityCardGenerator()
    
    # Test case: Biology question that should NOT get chemistry images
    biology_card_text = "The {{c1::occipital lobe}} is located in the posterior part of the cerebral cortex and is primarily responsible for processing visual information from the eyes."
    
    # Mock chemistry images that should be rejected
    chemistry_images = [
        {
            'description': 'Periodic table of chemical elements showing atomic numbers and symbols',
            'data_url': 'data:image/jpeg;base64,' + 'A' * 12000,  # Large enough to pass size filter
            'url': 'mock://chemistry1.jpg'
        },
        {
            'description': 'Chemical equation showing molecular bonds and reactions',
            'data_url': 'data:image/jpeg;base64,' + 'B' * 12000,
            'url': 'mock://chemistry2.jpg'
        },
        {
            'description': 'Diagram of molecular structure with hydrogen and carbon atoms',
            'data_url': 'data:image/jpeg;base64,' + 'C' * 12000,
            'url': 'mock://chemistry3.jpg'
        }
    ]
    
    # Mock relevant biology images that should be accepted
    biology_images = [
        {
            'description': 'Anatomical diagram of human brain showing the occipital lobe location',
            'data_url': 'data:image/jpeg;base64,' + 'D' * 12000,
            'url': 'mock://biology1.jpg'
        },
        {
            'description': 'Cross-section of brain highlighting visual cortex in occipital region',
            'data_url': 'data:image/jpeg;base64=' + 'E' * 12000,
            'url': 'mock://biology2.jpg'
        }
    ]
    
    print(f"Testing card: {biology_card_text[:60]}...")
    print(f"Available images: {len(chemistry_images)} chemistry + {len(biology_images)} biology")
    print()
    
    # Test 1: Chemistry images should be rejected
    print("🧪 Testing Chemistry Image Rejection:")
    chemistry_rejected = 0
    for i, img in enumerate(chemistry_images):
        is_relevant = generator._ai_evaluate_image_relevance(img, biology_card_text)
        status = "❌ REJECTED" if not is_relevant else "⚠️ ACCEPTED"
        print(f"  {i+1}. {img['description'][:50]}... -> {status}")
        if not is_relevant:
            chemistry_rejected += 1
    
    print()
    
    # Test 2: Biology images should be accepted
    print("🧠 Testing Biology Image Acceptance:")
    biology_accepted = 0
    for i, img in enumerate(biology_images):
        is_relevant = generator._ai_evaluate_image_relevance(img, biology_card_text)
        status = "✅ ACCEPTED" if is_relevant else "⚠️ REJECTED"
        print(f"  {i+1}. {img['description'][:50]}... -> {status}")
        if is_relevant:
            biology_accepted += 1
    
    print()
    
    # Test 3: Full pipeline test with mixed images
    print("🔄 Testing Full Pipeline with Mixed Images:")
    all_images = chemistry_images + biology_images
    
    # Mock the _select_best_image method to use our test images
    original_method = generator._get_images_for_card
    def mock_get_images(text):
        return all_images
    generator._get_images_for_card = mock_get_images
    
    selected_image = generator._select_best_image(biology_card_text, all_images)
    
    if selected_image:
        print(f"✅ Selected: {selected_image['description'][:60]}...")
        is_biology_image = selected_image in biology_images
        print(f"   Image type: {'🧠 Biology (CORRECT)' if is_biology_image else '🧪 Chemistry (INCORRECT)'}")
    else:
        print("❌ No image selected")
    
    # Restore original method
    generator._get_images_for_card = original_method
    
    print()
    print("📊 RESULTS SUMMARY:")
    print(f"   Chemistry images rejected: {chemistry_rejected}/{len(chemistry_images)} ({100*chemistry_rejected/len(chemistry_images):.0f}%)")
    print(f"   Biology images accepted: {biology_accepted}/{len(biology_images)} ({100*biology_accepted/len(biology_images):.0f}%)")
    
    # Success criteria
    chemistry_rejection_rate = chemistry_rejected / len(chemistry_images)
    biology_acceptance_rate = biology_accepted / len(biology_images)
    
    success = (chemistry_rejection_rate >= 0.8 and biology_acceptance_rate >= 0.8)
    
    if success:
        print("🎉 SUCCESS: Cross-subject contamination prevention is working!")
        print("   The periodic table issue from card 5 has been resolved.")
    else:
        print("⚠️ WARNING: Some cross-subject contamination may still occur.")
    
    return success

if __name__ == "__main__":
    try:
        test_cross_subject_prevention()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()