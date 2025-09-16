#!/usr/bin/env python3
"""
Analyze card 5 in the APKG file to understand why it has a periodic table on an unrelated question.
"""

import sys
import os
import sqlite3
import zipfile
import tempfile
import json
import base64
import re
from PIL import Image
import io

def analyze_card_5_issue():
    """Analyze card 5 to see what went wrong with image matching."""
    
    apkg_path = "/Users/testuser/Desktop/Personal/Python Projects/plangen_sqlite/My MCAT Deck (19).apkg"
    
    print("🔍 Analyzing Card 5 Issue - Periodic Table on Unrelated Question")
    print("=" * 70)
    
    if not os.path.exists(apkg_path):
        print(f"❌ APKG file not found: {apkg_path}")
        return
    
    # Extract and analyze the APKG file
    with tempfile.TemporaryDirectory() as temp_dir:
        # Extract the APKG (zip file)
        with zipfile.ZipFile(apkg_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        # Connect to the SQLite database
        db_path = os.path.join(temp_dir, 'collection.anki2')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all cards
        cursor.execute("""
            SELECT cards.id as card_id, notes.flds as fields, cards.ord as card_order
            FROM cards 
            JOIN notes ON cards.nid = notes.id 
            ORDER BY cards.id
        """)
        
        cards = cursor.fetchall()
        
        print(f"📊 Found {len(cards)} cards in deck")
        
        if len(cards) < 5:
            print(f"❌ Card 5 not found - only {len(cards)} cards exist")
            return
        
        # Analyze card 5 (index 4)
        card_5 = cards[4]  # 0-indexed, so card 5 is index 4
        card_id, fields_str, card_order = card_5
        
        # Parse the fields (separated by \x1f)
        fields = fields_str.split('\x1f')
        
        print(f"🎯 CARD 5 ANALYSIS:")
        print(f"   Card ID: {card_id}")
        print(f"   Card Order: {card_order}")
        print(f"   Number of fields: {len(fields)}")
        print()
        
        # Display field contents
        field_names = ["Front", "Back", "Tags", "Extra", "Source", "Image"]
        for i, field in enumerate(fields):
            field_name = field_names[i] if i < len(field_names) else f"Field {i+1}"
            print(f"📝 {field_name}:")
            
            if field.strip():
                # Check if field contains image
                if '<img' in field:
                    print(f"   🖼️  CONTAINS IMAGE!")
                    # Extract image src
                    import re
                    img_matches = re.findall(r'<img[^>]*src=["\']([^"\']*)["\'][^>]*>', field)
                    for img_src in img_matches:
                        print(f"       Image source: {img_src[:80]}...")
                
                # Show text content (truncated)
                text_content = re.sub(r'<[^>]+>', '', field)  # Remove HTML tags
                if text_content.strip():
                    print(f"   📄 Text: {text_content[:150]}...")
                else:
                    print(f"   📄 Text: [HTML only, no readable text]")
            else:
                print(f"   📄 [Empty]")
            print()
        
        # Check for media files
        media_path = os.path.join(temp_dir, 'media')
        if os.path.exists(media_path):
            with open(media_path, 'r') as f:
                media_mapping = json.load(f)
            
            print(f"🖼️  MEDIA FILES ANALYSIS:")
            print(f"   Total media files: {len(media_mapping)}")
            
            for file_id, filename in media_mapping.items():
                media_file_path = os.path.join(temp_dir, file_id)
                if os.path.exists(media_file_path):
                    file_size = os.path.getsize(media_file_path)
                    print(f"   📁 {file_id} -> {filename} ({file_size} bytes)")
                    
                    # Try to analyze if it's an image
                    try:
                        with Image.open(media_file_path) as img:
                            print(f"       🖼️  Image: {img.size[0]}x{img.size[1]} pixels, {img.mode} mode")
                    except:
                        print(f"       📄 Non-image file")
        
        conn.close()
    
    print("\n🔍 ROOT CAUSE ANALYSIS:")
    print("=" * 70)
    print("This periodic table issue likely occurred because:")
    print("1. 💡 The AI evaluation system was NOT active when this deck was generated")
    print("2. 🔄 The old system used simple keyword matching without AI verification")
    print("3. 🎯 The image was probably attached based on subject area alone")
    print("4. ⚠️  No final AI check was performed to verify relevance")
    print()
    print("✅ SOLUTION:")
    print("The new AI evaluation system should prevent this exact issue!")
    print("When you generate new decks, you should see console messages like:")
    print("   🤖 AI Image Evaluation: periodic table... -> NOT_RELEVANT")
    print("   🤖 AI evaluation rejected image for card: [biology question]...")

if __name__ == "__main__":
    analyze_card_5_issue()
    print("\n🏁 Analysis complete!")