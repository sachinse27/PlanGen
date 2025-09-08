
import json
from typing import List, Dict
from .llm_service import LLMService

SYSTEM_HINT = (
    "Return a JSON array of cards. Each item: {front, back, tags:[], type:(basic|cloze)}. "
    "Prefer mechanisms, cause-effect, definitions; avoid trivia."
)

PROMPT_TEMPLATE = (
    "You are an MCAT card generator. Given study notes, extract high-yield facts and produce 20–60 cards.\n"
    "Notes:\n"
)

llm = LLMService()

def generate_cards_from_notes(notes: str, quality: str = "fast") -> List[Dict]:
    prompt = PROMPT_TEMPLATE + notes[:5000] + "\n" + SYSTEM_HINT
    mode = "small" if quality == "fast" else "main"
    res = llm.call(prompt, mode=mode)
    try:
        # Strip markdown code blocks if present
        text = res.text.strip()
        if text.startswith('```json'):
            text = text[7:]  # Remove ```json
        if text.endswith('```'):
            text = text[:-3]  # Remove trailing ```
        text = text.strip()
        
        data = json.loads(text)
        if isinstance(data, dict) and "cards" in data:
            data = data["cards"]
    except Exception as e:
        data = [{"front": "What is ATP?", "back": "Adenosine triphosphate, cellular energy currency.", "tags": ["Bio 1A"], "type": "basic"}]
    return data
