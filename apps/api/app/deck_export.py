
import os, tempfile, uuid
import genanki
from typing import List, Dict

MODEL_BASIC = genanki.Model(
    1607392319,
    'PlanGen Basic',
    fields=[{'name': 'Front'}, {'name': 'Back'}, {'name': 'Tags'}],
    templates=[{
        'name': 'Card 1',
        'qfmt': '{{Front}}',
        'afmt': '{{Front}}<hr id="answer">{{Back}}\n<div style="font-size:10px;color:#888;">{{Tags}}</div>'
    }]
)

MODEL_CLOZE = genanki.Model(
    9988776611,
    'PlanGen Cloze',
    fields=[{'name': 'Text'}, {'name': 'Extra'}, {'name': 'Tags'}],
    templates=[{
        'name': 'Cloze',
        'qfmt': '{{cloze:Text}}',
        'afmt': '{{cloze:Text}}\n{{Extra}}\n<div style="font-size:10px;color:#888;">{{Tags}}</div>'
    }],
    model_type=1
)

def build_apkg(deck_title: str, cards: List[Dict]) -> str:
    # Debug: log the number of cards being processed
    print(f"Building deck '{deck_title}' with {len(cards)} cards")
    
    # Generate a safe deck ID that fits in SQLite INTEGER range
    deck_id = abs(hash(deck_title + str(uuid.uuid4()))) % (2**31 - 1)
    deck = genanki.Deck(deck_id, deck_title)
    
    cards_added = 0
    for i, c in enumerate(cards):
        ctype = (c.get('type') or 'basic').lower()
        tags = c.get('tags') or []
        hierarchical_tags = c.get('hierarchicalTags') or []
        all_tags = list(set(tags + hierarchical_tags))  # Combine and dedupe tags
        tag_string = ' '.join(all_tags) if all_tags else ''
        
        # Debug first card
        if i == 0:
            print(f"First card data: type={ctype}, front={c.get('front', '')[:50]}..., back={c.get('back', '')[:50]}...")
        
        if ctype == 'cloze':
            # For cloze cards, use the fillInTheBlank question if available
            if c.get('fillInTheBlank') and c.get('fillInTheBlank', {}).get('question'):
                cloze_text = c['fillInTheBlank']['question']
            else:
                # Fallback: Convert front text to cloze format if not already formatted
                front_text = c.get('front', '')
                if '{{c1::' not in front_text:
                    # Simple conversion: make the last important word a cloze
                    words = front_text.split()
                    if len(words) > 2:
                        # Find a key word to make cloze (usually a noun or important term)
                        cloze_text = front_text  # Use as-is if we can't convert
                    else:
                        cloze_text = front_text
                else:
                    cloze_text = front_text
            
            extra_info = c.get('back', '')
            note = genanki.Note(model=MODEL_CLOZE, fields=[cloze_text, extra_info, tag_string])
        else:
            # Basic cards - ensure front and back have content
            front_text = c.get('front', 'Question')
            back_text = c.get('back', 'Answer')
            
            # Add image to back if available
            if c.get('imageUrl') and c['imageUrl'].startswith('data:image'):
                # For embedded images, we'd need to extract and add them separately
                # For now, just add a note about the image
                back_text += '\n\n[Image from source document]'
            
            # Add video links if available
            if c.get('videoLinks'):
                doc_links = c['videoLinks'].get('documentLinks', [])
                if doc_links:
                    back_text += '\n\nReferences:\n' + '\n'.join(doc_links[:2])  # Limit to 2 links
            
            note = genanki.Note(model=MODEL_BASIC, fields=[front_text, back_text, tag_string])
        
        deck.add_note(note)
        cards_added += 1
    
    print(f"Added {cards_added} cards to deck")
    
    pkg = genanki.Package(deck)
    tmp = tempfile.gettempdir()
    path = os.path.join(tmp, f"plangen_{uuid.uuid4().hex}.apkg")
    pkg.write_to_file(path)
    print(f"Saved deck to: {path}")
    
    # Verify file exists and has size
    if os.path.exists(path):
        file_size = os.path.getsize(path)
        print(f"File size: {file_size} bytes")
        if file_size < 1000:
            print("WARNING: File seems too small, deck might be empty!")
    
    return path
