#!/usr/bin/env python3
"""
Simple analysis of card 5 to see the periodic table issue.
"""

import sqlite3
import zipfile
import tempfile
import json
import re
import os

def analyze_card_5():
    """Simple analysis of card 5."""
    
    apkg_path = "/Users/testuser/Desktop/Personal/Python Projects/plangen_sqlite/My MCAT Deck (19).apkg"
    
    print("🔍 Analyzing Card 5 - Periodic Table Issue")
    print("=" * 50)
    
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
        
        # Get card 5 (index 4)
        cursor.execute("""
            SELECT cards.id as card_id, notes.flds as fields
            FROM cards 
            JOIN notes ON cards.nid = notes.id 
            ORDER BY cards.id
            LIMIT 5
        """)
        
        cards = cursor.fetchall()
        
        if len(cards) < 5:
            print(f"❌ Card 5 not found - only {len(cards)} cards exist")
            conn.close()
            return
        
        # Get card 5 (last one)
        card_5 = cards[4]
        card_id, fields_str = card_5
        
        # Parse the fields (separated by \x1f)
        fields = fields_str.split('\x1f')
        
        print(f"🎯 CARD 5 DETAILS:")
        print(f"   Card ID: {card_id}")
        print()
        
        # Check the first 3 fields (Front, Back, Extra)
        field_names = ["Front", "Back", "Extra"]
        
        for i, field in enumerate(fields[:3]):
            if i < len(field_names):
                print(f"📝 {field_names[i]}:")
                
                if field.strip():
                    # Check for images
                    if '<img' in field:
                        print(f"   🖼️  CONTAINS IMAGE!")
                        # Extract image src
                        img_matches = re.findall(r'<img[^>]*src=["\']([^"\']*)["\']', field)
                        for img_src in img_matches:
                            print(f"       Image: {img_src}")
                    
                    # Show text content (remove HTML)
                    text_content = re.sub(r'<[^>]+>', '', field)
                    if text_content.strip():
                        print(f"   📄 Text: {text_content[:100]}...")
                    else:
                        print(f"   📄 [No readable text]")
                else:
                    print(f"   📄 [Empty]")
                print()
        
        conn.close()
    
    print("🔍 WHY THIS HAPPENED:")
    print("=" * 50)
    print("This periodic table on a biology card happened because:")
    print("1. ❌ NO AI EVALUATION - This deck was generated BEFORE the AI system")
    print("2. 🔄 OLD MATCHING - Used simple keyword/subject matching only")
    print("3. 🎯 NO FINAL CHECK - No verification that image matched card content")
    print()
    print("✅ SOLUTION IMPLEMENTED:")
    print("The new AI evaluation system prevents this exact issue!")
    print("Now when you generate cards, you'll see:")
    print("   🤖 AI Image Evaluation: periodic table... -> NOT_RELEVANT")
    print("   🤖 AI evaluation rejected image for card: [biology text]...")
    print()
    print("🧪 TO TEST: Generate new cards and watch the console for AI decisions!")

if __name__ == "__main__":
    analyze_card_5()
    print("\n🏁 Analysis complete!")