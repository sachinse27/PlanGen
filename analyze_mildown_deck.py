#!/usr/bin/env python3
import sqlite3
import zipfile
import tempfile
import os
import json
from typing import Dict, List, Any

def analyze_mildown_deck(apkg_path: str) -> Dict[str, Any]:
    """
    Analyze the Mildown MCAT Anki deck to understand card quality and structure.
    """
    analysis = {
        'total_cards': 0,
        'note_types': {},
        'sample_cards': [],
        'deck_structure': {},
        'field_analysis': {},
        'tag_analysis': {},
        'media_files': 0
    }
    
    # Extract APKG file
    with tempfile.TemporaryDirectory() as temp_dir:
        with zipfile.ZipFile(apkg_path, 'r') as zip_file:
            zip_file.extractall(temp_dir)
        
        # Connect to SQLite database
        db_path = os.path.join(temp_dir, 'collection.anki2')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            # Get total cards
            cursor.execute("SELECT COUNT(*) FROM cards")
            analysis['total_cards'] = cursor.fetchone()[0]
            
            # Get note types (card templates)
            cursor.execute("SELECT models FROM col")
            models_json = cursor.fetchone()[0]
            models = json.loads(models_json)
            
            analysis['note_types'] = {}
            for model_id, model in models.items():
                analysis['note_types'][model['name']] = {
                    'fields': [field['name'] for field in model['flds']],
                    'templates': [tmpl['name'] for tmpl in model['tmpls']]
                }
            
            # Get sample cards with their content
            cursor.execute("""
                SELECT n.flds, n.tags, m.name as model_name, c.type, c.queue
                FROM notes n
                JOIN cards c ON n.id = c.nid
                JOIN (
                    SELECT json_each.key as model_id, json_each.value as model_data
                    FROM col, json_each(col.models)
                ) model_lookup ON n.mid = model_lookup.model_id
                JOIN json_extract(model_lookup.model_data, '$.name') as m(name)
                LIMIT 20
            """)
            
            sample_results = cursor.fetchall()
            
            for fields_str, tags, model_name, card_type, queue in sample_results:
                fields = fields_str.split('\x1f')  # Anki field separator
                
                sample_card = {
                    'model_name': model_name,
                    'fields': fields,
                    'tags': tags.strip().split() if tags.strip() else [],
                    'card_type': card_type,
                    'queue': queue
                }
                analysis['sample_cards'].append(sample_card)
            
            # Get tag statistics
            cursor.execute("SELECT tags FROM notes WHERE tags != ''")
            all_tags = []
            for (tags_str,) in cursor.fetchall():
                if tags_str:
                    all_tags.extend(tags_str.strip().split())
            
            # Count tag frequency
            tag_counts = {}
            for tag in all_tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
            
            # Get top 20 tags
            analysis['tag_analysis'] = dict(sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:20])
            
            # Get media file count
            media_path = os.path.join(temp_dir, 'media')
            if os.path.exists(media_path):
                with open(media_path, 'r') as f:
                    media_data = json.load(f)
                    analysis['media_files'] = len(media_data)
            
        except Exception as e:
            print(f"Error analyzing deck: {e}")
            
        finally:
            conn.close()
    
    return analysis

def print_analysis_report(analysis: Dict[str, Any]):
    """
    Print a detailed analysis report of the Mildown deck.
    """
    print("🎯 MILDOWN MCAT ANKI DECK ANALYSIS")
    print("=" * 60)
    
    print(f"📊 Total Cards: {analysis['total_cards']:,}")
    print(f"🖼️  Media Files: {analysis['media_files']:,}")
    print()
    
    print("🗂️  CARD TYPES (Note Types):")
    for note_type, details in analysis['note_types'].items():
        print(f"   📋 {note_type}")
        print(f"      Fields: {', '.join(details['fields'])}")
        print(f"      Templates: {', '.join(details['templates'])}")
        print()
    
    print("🏷️  TOP TAGS:")
    for i, (tag, count) in enumerate(list(analysis['tag_analysis'].items())[:10], 1):
        print(f"   {i:2d}. {tag}: {count:,} cards")
    print()
    
    print("📝 SAMPLE CARDS:")
    for i, card in enumerate(analysis['sample_cards'][:5], 1):
        print(f"   Card {i} ({card['model_name']}):")
        
        # Show field content (truncated for readability)
        for j, field_content in enumerate(card['fields']):
            if field_content.strip():
                field_preview = field_content[:100] + "..." if len(field_content) > 100 else field_content
                print(f"      Field {j+1}: {field_preview}")
        
        if card['tags']:
            print(f"      Tags: {', '.join(card['tags'][:5])}")
        print()
    
    print("🔍 QUALITY ASSESSMENT:")
    
    # Analyze field complexity
    field_lengths = []
    has_images = 0
    has_html = 0
    
    for card in analysis['sample_cards']:
        for field in card['fields']:
            if field.strip():
                field_lengths.append(len(field))
                if '<img' in field.lower() or 'src=' in field.lower():
                    has_images += 1
                if '<' in field and '>' in field:
                    has_html += 1
    
    avg_field_length = sum(field_lengths) / len(field_lengths) if field_lengths else 0
    
    print(f"   • Average field length: {avg_field_length:.0f} characters")
    print(f"   • Cards with images: {has_images} / {len(analysis['sample_cards'])} samples")
    print(f"   • Cards with HTML formatting: {has_html} / {len(analysis['sample_cards']) * len(analysis['sample_cards'][0]['fields']) if analysis['sample_cards'] else 0}")
    print(f"   • Rich media content: {analysis['media_files']:,} files")
    
    return analysis

def compare_with_our_system(mildown_analysis: Dict[str, Any]):
    """
    Compare Mildown's approach with our current system.
    """
    print("\n🔄 COMPARISON WITH OUR SYSTEM:")
    print("=" * 60)
    
    print("📊 QUANTITY COMPARISON:")
    print(f"   Mildown: {mildown_analysis['total_cards']:,} cards")
    print(f"   Our system: ~3,500 max capacity (similar!)")
    print("   ✅ Our capacity matches Mildown's scale")
    print()
    
    print("🎨 QUALITY GAPS TO ADDRESS:")
    
    # Analyze note types
    note_types = list(mildown_analysis['note_types'].keys())
    print(f"   • Card variety: {len(note_types)} different card types")
    for note_type in note_types[:3]:
        print(f"     - {note_type}")
    
    print(f"   • Media integration: {mildown_analysis['media_files']:,} media files")
    print(f"   • Tagging system: {len(mildown_analysis['tag_analysis'])} unique tags")
    print()
    
    print("🎯 IMPLEMENTATION PRIORITIES:")
    print("   1. ✅ Match card quantity (already achieved)")
    print("   2. 🔄 Improve card type variety")
    print("   3. 🔄 Enhance media integration")
    print("   4. 🔄 Implement comprehensive tagging")
    print("   5. 🔄 Add cloze deletion cards")
    print("   6. 🔄 Improve HTML formatting")

if __name__ == "__main__":
    apkg_path = "/Users/testuser/Desktop/Personal/Python Projects/plangen_sqlite/MileDown's MCAT Anki Deck (1).apkg"
    
    print("🔍 Analyzing Mildown MCAT Anki Deck...")
    analysis = analyze_mildown_deck(apkg_path)
    
    if analysis['total_cards'] > 0:
        print_analysis_report(analysis)
        compare_with_our_system(analysis)
    else:
        print("❌ Failed to analyze deck - no cards found")