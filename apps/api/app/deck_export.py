
import os, tempfile, uuid
import genanki
from typing import List, Dict
import base64
import hashlib
import mimetypes
import re

def _build_references_html(card: Dict) -> str:
    """Build HTML for educational references."""
    references = card.get('references', {})
    if not references:
        return ""
    
    html_parts = []
    
    # Add educational links
    educational_links = references.get('educationalLinks', [])
    if educational_links:
        html_parts.append('<hr style="margin: 20px 0; border: 1px solid #e5e7eb;">')
        html_parts.append('<div style="font-weight: 600; color: #374151; margin-bottom: 8px;">📚 Educational Resources:</div>')
        for link in educational_links[:2]:  # Limit to 2 links
            html_parts.append(f'<div style="margin-bottom: 4px;"><a href="{link}" style="color: #3b82f6; text-decoration: underline;" target="_blank">Learn More</a></div>')
    
    # Add video links
    video_links = references.get('videoLinks', [])
    if video_links:
        if not educational_links:
            html_parts.append('<hr style="margin: 20px 0; border: 1px solid #e5e7eb;">')
        html_parts.append('<div style="font-weight: 600; color: #374151; margin: 12px 0 8px 0;">🎥 Video Resources:</div>')
        for link in video_links[:2]:  # Limit to 2 links
            html_parts.append(f'<div style="margin-bottom: 4px;"><a href="{link}" style="color: #ef4444; text-decoration: underline;" target="_blank">Watch Video</a></div>')
    
    # Add suggested searches
    suggested_searches = references.get('suggestedSearches', [])
    if suggested_searches:
        if not educational_links and not video_links:
            html_parts.append('<hr style="margin: 20px 0; border: 1px solid #e5e7eb;">')
        html_parts.append('<div style="font-weight: 600; color: #374151; margin: 12px 0 8px 0;">🔍 Suggested Searches:</div>')
        for search in suggested_searches[:3]:  # Limit to 3 searches
            encoded_search = search.replace(' ', '+')
            html_parts.append(f'<div style="margin-bottom: 4px; font-style: italic; color: #6b7280;">"{search}"</div>')
    
    return '\n'.join(html_parts) if html_parts else ""

MODEL_BASIC = genanki.Model(
    1607392319,
    'PlanGen Basic',
    fields=[{'name': 'Front'}, {'name': 'Back'}, {'name': 'Tags'}],
    templates=[{
        'name': 'Card 1',
        'qfmt': '''
<div class="card">
    <div class="card-header">
        <span class="card-type">Basic Card</span>
    </div>
    <div class="question">
        {{Front}}
    </div>
</div>

<style>
.card { 
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; 
    max-width: 500px; 
    margin: 20px auto; 
    background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
    border-radius: 12px; 
    padding: 24px; 
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
.card-header { 
    text-align: center; 
    margin-bottom: 20px; 
}
.card-type { 
    background: #3b82f6; 
    color: white; 
    padding: 6px 12px; 
    border-radius: 20px; 
    font-size: 12px; 
    font-weight: 600; 
}
.question { 
    font-size: 18px; 
    font-weight: 500; 
    line-height: 1.6; 
    color: #1f2937; 
    text-align: center; 
}
img { 
    max-width: 100%; 
    height: auto; 
    border-radius: 8px; 
    margin: 16px 0; 
    box-shadow: 0 2px 8px rgba(0,0,0,0.1); 
}
</style>
        ''',
        'afmt': '''
<div class="card">
    <div class="card-header">
        <span class="card-type">Basic Card</span>
    </div>
    <div class="question">
        {{Front}}
    </div>
    <hr class="divider">
    <div class="answer-label">Answer:</div>
    <div class="answer">
        {{Back}}
    </div>
    <div class="tags">{{Tags}}</div>
</div>

<style>
.card { 
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; 
    max-width: 500px; 
    margin: 20px auto; 
    background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
    border-radius: 12px; 
    padding: 24px; 
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
.card-header { 
    text-align: center; 
    margin-bottom: 20px; 
}
.card-type { 
    background: #3b82f6; 
    color: white; 
    padding: 6px 12px; 
    border-radius: 20px; 
    font-size: 12px; 
    font-weight: 600; 
}
.question { 
    font-size: 18px; 
    font-weight: 500; 
    line-height: 1.6; 
    color: #1f2937; 
    text-align: center; 
    margin-bottom: 16px;
}
.divider { 
    border: none; 
    height: 2px; 
    background: linear-gradient(90deg, transparent, #3b82f6, transparent); 
    margin: 20px 0; 
}
.answer-label { 
    font-size: 14px; 
    font-weight: 600; 
    color: #6b7280; 
    margin-bottom: 12px; 
    text-align: center; 
}
.answer { 
    font-size: 16px; 
    line-height: 1.6; 
    color: #374151; 
    background: white; 
    padding: 16px; 
    border-radius: 8px; 
    border-left: 4px solid #10b981; 
    margin-bottom: 16px;
}
.tags { 
    font-size: 10px; 
    color: #9ca3af; 
    text-align: center; 
    border-top: 1px solid #e5e7eb; 
    padding-top: 12px; 
    margin-top: 12px; 
}
img { 
    max-width: 100%; 
    height: auto; 
    border-radius: 8px; 
    margin: 16px 0; 
    box-shadow: 0 2px 8px rgba(0,0,0,0.1); 
    display: block;
    margin-left: auto;
    margin-right: auto;
}
</style>
        '''
    }]
)

MODEL_CLOZE = genanki.Model(
    9988776611,
    'PlanGen Cloze',
    fields=[{'name': 'Text'}, {'name': 'Extra'}, {'name': 'Tags'}],
    templates=[{
        'name': 'Cloze',
        'qfmt': '''
<div class="card">
    <div class="card-header">
        <span class="card-type">Fill-in-the-blank</span>
    </div>
    <div class="question">
        {{cloze:Text}}
    </div>
</div>

<style>
.card { 
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; 
    max-width: 500px; 
    margin: 20px auto; 
    background: linear-gradient(135deg, #fef3c7 0%, #fbbf24 100%);
    border-radius: 12px; 
    padding: 24px; 
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
.card-header { 
    text-align: center; 
    margin-bottom: 20px; 
}
.card-type { 
    background: #f59e0b; 
    color: white; 
    padding: 6px 12px; 
    border-radius: 20px; 
    font-size: 12px; 
    font-weight: 600; 
}
.question { 
    font-size: 18px; 
    font-weight: 500; 
    line-height: 1.6; 
    color: #1f2937; 
    text-align: center; 
}
.cloze { 
    background: #fbbf24; 
    color: #92400e; 
    padding: 4px 8px; 
    border-radius: 6px; 
    font-weight: 700; 
}
img { 
    max-width: 100%; 
    height: auto; 
    border-radius: 8px; 
    margin: 16px 0; 
    box-shadow: 0 2px 8px rgba(0,0,0,0.1); 
    display: block;
    margin-left: auto;
    margin-right: auto;
}
</style>
        ''',
        'afmt': '''
<div class="card">
    <div class="card-header">
        <span class="card-type">Fill-in-the-blank</span>
    </div>
    <div class="question">
        {{cloze:Text}}
    </div>
    {{#Extra}}
    <hr class="divider">
    <div class="answer-label">Additional Information:</div>
    <div class="answer">
        {{Extra}}
    </div>
    {{/Extra}}
    <div class="tags">{{Tags}}</div>
</div>

<style>
.card { 
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; 
    max-width: 500px; 
    margin: 20px auto; 
    background: linear-gradient(135deg, #fef3c7 0%, #fbbf24 100%);
    border-radius: 12px; 
    padding: 24px; 
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
.card-header { 
    text-align: center; 
    margin-bottom: 20px; 
}
.card-type { 
    background: #f59e0b; 
    color: white; 
    padding: 6px 12px; 
    border-radius: 20px; 
    font-size: 12px; 
    font-weight: 600; 
}
.question { 
    font-size: 18px; 
    font-weight: 500; 
    line-height: 1.6; 
    color: #1f2937; 
    text-align: center; 
    margin-bottom: 16px;
}
.cloze { 
    background: #10b981; 
    color: white; 
    padding: 4px 8px; 
    border-radius: 6px; 
    font-weight: 700; 
}
.divider { 
    border: none; 
    height: 2px; 
    background: linear-gradient(90deg, transparent, #f59e0b, transparent); 
    margin: 20px 0; 
}
.answer-label { 
    font-size: 14px; 
    font-weight: 600; 
    color: #92400e; 
    margin-bottom: 12px; 
    text-align: center; 
}
.answer { 
    font-size: 16px; 
    line-height: 1.6; 
    color: #374151; 
    background: white; 
    padding: 16px; 
    border-radius: 8px; 
    border-left: 4px solid #f59e0b; 
    margin-bottom: 16px;
}
.tags { 
    font-size: 10px; 
    color: #92400e; 
    text-align: center; 
    border-top: 1px solid #fbbf24; 
    padding-top: 12px; 
    margin-top: 12px; 
}
img { 
    max-width: 100%; 
    height: auto; 
    border-radius: 8px; 
    margin: 16px 0; 
    box-shadow: 0 2px 8px rgba(0,0,0,0.1); 
    display: block;
    margin-left: auto;
    margin-right: auto;
}
</style>
        '''
    }],
    model_type=1
)

def extract_base64_image(data_url: str, temp_dir: str) -> str:
    """Extract base64 image data and save as temporary file for Anki media"""
    try:
        # Parse data URL: data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD...
        if not data_url.startswith('data:image'):
            return None
        
        # Extract mime type and base64 data
        header, encoded = data_url.split(',', 1)
        mime_type = header.split(':')[1].split(';')[0]
        
        # Get file extension from mime type
        ext = mimetypes.guess_extension(mime_type)
        if not ext:
            ext = '.jpg'  # Default fallback
        
        # Generate unique filename
        filename = f"plangen_img_{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(temp_dir, filename)
        
        # Decode and save image
        image_data = base64.b64decode(encoded)
        with open(filepath, 'wb') as f:
            f.write(image_data)
        
        print(f"Saved image: {filename} ({len(image_data)} bytes)")
        return filename
    except Exception as e:
        print(f"Failed to extract image from data URL: {e}")
        return None

def load_cards_from_apkg(apkg_path: str) -> List[Dict]:
    """Load cards from an existing APKG file."""
    # For now, return empty list as this is used for preview functionality
    # This would need proper implementation to read from APKG SQLite database
    return []

def build_apkg(deck_title: str, cards: List[Dict]) -> str:
    # Debug: log the number of cards being processed
    print(f"Building deck '{deck_title}' with {len(cards)} cards")
    
    # Generate a safe deck ID that fits in SQLite INTEGER range
    deck_id = abs(hash(deck_title + str(uuid.uuid4()))) % (2**31 - 1)
    deck = genanki.Deck(deck_id, deck_title)
    
    # Create temporary directory for media files
    tmp = tempfile.gettempdir()
    media_dir = os.path.join(tmp, f"plangen_media_{uuid.uuid4().hex}")
    os.makedirs(media_dir, exist_ok=True)
    media_files = []
    
    cards_added = 0
    print(f"Processing {len(cards)} cards, media_dir: {media_dir}")  # Debug
    for i, c in enumerate(cards):
        print(f"Card {i} keys: {c.keys()}")  # Debug what fields each card has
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
            
            # Add educational references to cloze cards
            references_html = _build_references_html(c)
            if references_html:
                extra_info += references_html
            
            # Add image to extra info if available (for cloze cards)
            if c.get('imageUrl'):
                print(f"Cloze card {i} has imageUrl: {c['imageUrl'][:100]}...")  # Debug
                if c['imageUrl'].startswith('data:image'):
                    # Extract and save image file for proper Anki media handling
                    image_filename = extract_base64_image(c['imageUrl'], media_dir)
                    if image_filename:
                        media_files.append(os.path.join(media_dir, image_filename))
                        extra_info += f'\n\n<img src="{image_filename}" style="max-width: 400px;">'
                        print(f"Added image {image_filename} to cloze card {i}")
                    else:
                        extra_info += '\n\n[Image from source document - could not process]'
                        print(f"Failed to process image for cloze card {i}")
                else:
                    extra_info += f'\n\n[Image URL: {c["imageUrl"]}]'
                    print(f"Cloze card {i} has non-data URL image: {c['imageUrl']}")
            else:
                print(f"Cloze card {i} has no image")  # Debug
            
            note = genanki.Note(model=MODEL_CLOZE, fields=[cloze_text, extra_info, tag_string])
        else:
            # Basic cards - ensure front and back have content
            front_text = c.get('front', 'Question')
            back_text = c.get('back', 'Answer')
            
            # Add image to back if available
            if c.get('imageUrl'):
                print(f"Card {i} has imageUrl: {c['imageUrl'][:100]}...")  # Debug
                if c['imageUrl'].startswith('data:image'):
                    # Extract and save image file for proper Anki media handling
                    image_filename = extract_base64_image(c['imageUrl'], media_dir)
                    if image_filename:
                        media_files.append(os.path.join(media_dir, image_filename))
                        back_text += f'\n\n<img src="{image_filename}" style="max-width: 400px;">'
                        print(f"Added image {image_filename} to card {i}")
                    else:
                        back_text += '\n\n[Image from source document - could not process]'
                        print(f"Failed to process image for card {i}")
                else:
                    back_text += f'\n\n[Image URL: {c["imageUrl"]}]'
                    print(f"Card {i} has non-data URL image: {c['imageUrl']}")
            else:
                print(f"Card {i} has no image")  # Debug
            
            # Add educational references if available
            references_html = _build_references_html(c)
            if references_html:
                back_text += references_html
            
            note = genanki.Note(model=MODEL_BASIC, fields=[front_text, back_text, tag_string])
        
        deck.add_note(note)
        cards_added += 1
    
    print(f"Added {cards_added} cards to deck")
    
    # Create package with media files
    if media_files:
        print(f"Including {len(media_files)} media files in deck")
        pkg = genanki.Package(deck, media_files=media_files)
    else:
        pkg = genanki.Package(deck)
    
    # Save to temporary file
    apkg_path = os.path.join(tmp, f"plangen_{uuid.uuid4().hex}.apkg")
    pkg.write_to_file(apkg_path)
    print(f"Saved deck to: {apkg_path}")
    
    # Verify file exists and has size
    if os.path.exists(apkg_path):
        file_size = os.path.getsize(apkg_path)
        print(f"File size: {file_size} bytes")
        if file_size < 1000:
            print("WARNING: File seems too small, deck might be empty!")
    
    # Clean up temporary media directory
    try:
        import shutil
        if os.path.exists(media_dir):
            shutil.rmtree(media_dir)
            print(f"Cleaned up temporary media directory: {media_dir}")
    except Exception as e:
        print(f"Warning: Could not clean up media directory: {e}")
    
    return apkg_path
