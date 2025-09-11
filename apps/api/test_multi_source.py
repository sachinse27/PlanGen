#!/usr/bin/env python3

"""
Test script for Multi-Source MCAT Flashcard Generation
Tests the complete flow from MCAT verification to flashcard generation
"""

import sys
import os

# Add the current directory to the path so we can import app modules
sys.path.insert(0, os.path.dirname(__file__))

from app.multi_source_processor import MultiSourceProcessor
from app.mildown_quality_cardgen import MildownQualityCardGenerator

def test_mcat_verification():
    """Test MCAT relevance verification"""
    print("🧪 Testing MCAT Relevance Verification")
    print("=" * 50)
    
    processor = MultiSourceProcessor()
    
    # Test cases
    test_cases = [
        {
            'content': '''
            The mitochondria is the powerhouse of the cell. It contains the electron transport chain
            which is crucial for ATP synthesis through oxidative phosphorylation. The inner membrane
            of the mitochondria contains cristae that increase the surface area for ATP production.
            ''',
            'expected': True,
            'subject': 'biology'
        },
        {
            'content': '''
            The periodic table organizes elements by atomic number. Hydrogen has one proton,
            while carbon has six protons. Chemical bonds form between atoms to create molecules.
            Ionic bonds form between metals and nonmetals, while covalent bonds form between nonmetals.
            ''',
            'expected': True,
            'subject': 'chemistry'
        },
        {
            'content': '''
            How to cook the perfect pasta: Start with boiling water, add salt, then add the pasta.
            Cook for the time specified on the package. Drain the water and serve with your favorite sauce.
            ''',
            'expected': False,
            'subject': 'unknown'
        },
        {
            'content': '''
            Social learning theory suggests that people learn through observation, imitation, and modeling.
            Albert Bandura's research with the Bobo doll demonstrated that children can learn aggressive
            behaviors by watching others. This has implications for understanding human development.
            ''',
            'expected': True,
            'subject': 'psychology'
        }
    ]
    
    correct_predictions = 0
    for i, case in enumerate(test_cases, 1):
        is_relevant, confidence, subject = processor.verify_mcat_relevance(
            case['content'], f"Test Case {i}"
        )
        
        print(f"\nTest {i}:")
        print(f"  Content: {case['content'][:80]}...")
        print(f"  Expected: {'RELEVANT' if case['expected'] else 'NOT_RELEVANT'}")
        print(f"  Result: {'RELEVANT' if is_relevant else 'NOT_RELEVANT'}")
        print(f"  Confidence: {confidence:.1%}")
        print(f"  Detected Subject: {subject}")
        
        if is_relevant == case['expected']:
            print(f"  ✅ CORRECT")
            correct_predictions += 1
        else:
            print(f"  ❌ INCORRECT")
    
    accuracy = correct_predictions / len(test_cases)
    print(f"\n📊 Accuracy: {correct_predictions}/{len(test_cases)} ({accuracy:.1%})")
    return accuracy

def test_multi_source_processing():
    """Test multi-source content processing"""
    print("\n🔄 Testing Multi-Source Processing")
    print("=" * 50)
    
    processor = MultiSourceProcessor()
    
    # Create test sources
    test_sources = {
        'text_inputs': [
            {
                'title': 'Biology Notes',
                'content': '''
                Cell division occurs through mitosis and meiosis. Mitosis produces two identical diploid cells,
                while meiosis produces four genetically different haploid gametes. During prophase, the chromatin
                condenses into visible chromosomes. The nuclear envelope breaks down during metaphase.
                '''
            },
            {
                'title': 'Chemistry Notes', 
                'content': '''
                Chemical equilibrium occurs when the rate of forward reaction equals the rate of reverse reaction.
                Le Chatelier's principle states that a system at equilibrium will respond to stress by shifting
                to counteract that stress. Temperature, pressure, and concentration changes can shift equilibrium.
                '''
            }
        ]
    }
    
    # Process sources
    combined_content = processor.process_multiple_sources(
        files=None,
        urls=None,
        text_inputs=test_sources['text_inputs']
    )
    
    print(f"Sources processed: {len(combined_content['source_map'])}")
    print(f"Subjects detected: {list(combined_content['subjects'].keys())}")
    print(f"Total content length: {len(combined_content['all_content'])} characters")
    
    # Test study order suggestion
    study_order = processor.suggest_study_order(combined_content)
    print(f"\n📚 Suggested study order:")
    for i, item in enumerate(study_order, 1):
        print(f"  {i}. {item['subject'].capitalize()} ({item['source_count']} sources)")
    
    return combined_content

def test_flashcard_generation():
    """Test flashcard generation from multi-source content"""
    print("\n🎴 Testing Flashcard Generation")
    print("=" * 50)
    
    # Get processed content
    processor = MultiSourceProcessor()
    combined_content = processor.process_multiple_sources(
        text_inputs=[{
            'title': 'MCAT Biology',
            'content': '''
            The cell membrane is selectively permeable and controls what enters and exits the cell.
            Phospholipids form a bilayer with hydrophilic heads facing outward and hydrophobic tails
            facing inward. Membrane proteins facilitate transport and communication. Active transport
            requires energy to move substances against concentration gradients, while passive transport
            moves substances down gradients without energy.
            '''
        }]
    )
    
    if not combined_content['subjects']:
        print("❌ No MCAT-relevant content found")
        return
    
    # Generate flashcards
    generator = MildownQualityCardGenerator()
    
    settings = {
        'includeImages': True,
        'includeVideoLinks': True,
        'useHierarchicalTags': True,
        'useFillInTheBlank': True,
        'subject': 'Biology',
        'difficultyLevel': 'intermediate',
        'cardCount': 5
    }
    
    # Get biology content
    biology_content = combined_content['subjects'].get('biology', {}).get('content', [''])
    if biology_content:
        content_text = '\n\n'.join(biology_content)
        
        cards = generator.generate_cards_from_notes(
            content_text,
            settings,
            quality="fast",
            extracted_content={'urls': [], 'images': []}
        )
        
        print(f"Generated {len(cards)} flashcards")
        
        # Display first card as example
        if cards:
            card = cards[0]
            print(f"\n📋 Sample Card:")
            print(f"  Front: {card.get('front', 'N/A')}")
            print(f"  Back: {card.get('back', 'N/A')}")
            if 'tags' in card:
                print(f"  Tags: {', '.join(card['tags'])}")
    
    return len(cards) if cards else 0

def main():
    """Run all tests"""
    print("🎓 Multi-Source MCAT Flashcard Generator - Test Suite")
    print("=" * 60)
    
    try:
        # Test 1: MCAT Verification
        accuracy = test_mcat_verification()
        
        # Test 2: Multi-source processing  
        combined_content = test_multi_source_processing()
        
        # Test 3: Flashcard generation
        card_count = test_flashcard_generation()
        
        print("\n🎉 Test Summary:")
        print(f"  ✅ MCAT Verification Accuracy: {accuracy:.1%}")
        print(f"  ✅ Sources Processed: {len(combined_content['source_map'])}")
        print(f"  ✅ Flashcards Generated: {card_count}")
        
        if accuracy >= 0.75 and len(combined_content['source_map']) > 0 and card_count > 0:
            print("\n🏆 ALL TESTS PASSED! Multi-source system is working correctly.")
        else:
            print("\n⚠️ Some tests need attention.")
            
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()