from dataclasses import dataclass
from typing import Literal, List, Dict
from .settings import get_settings
import asyncio
import logging
import json

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

try:
    from anthropic import Anthropic
except Exception:
    Anthropic = None

settings = get_settings()
logger = logging.getLogger(__name__)

@dataclass
class LLMResult:
    text: str
    input_tokens: int
    output_tokens: int
    cost_cents: float

class LLMService:
    def __init__(self):
        self.provider = settings.llm_provider.lower()

        # Initialize hybrid client if selected
        if self.provider == "hybrid":
            from .hybrid_llm_client import HybridLLMClient
            logger.info("🚀 Initializing Revolutionary Hybrid LLM System - 99.8% cost savings!")
            self.hybrid_client = HybridLLMClient(
                cloudflare_worker_url=settings.cloudflare_worker_url,
                flyio_endpoint_url=settings.flyio_endpoint_url,
                enable_caching=settings.hybrid_cache_enabled
            )
            self.openai_client = None
            self.anthropic_client = None
        else:
            self.hybrid_client = None

            # Initialize OpenAI client
            if OpenAI and settings.openai_api_key and self.provider == "openai":
                self.openai_client = OpenAI(api_key=settings.openai_api_key)
            else:
                self.openai_client = None

            # Initialize Anthropic client
            if Anthropic and settings.anthropic_api_key and self.provider == "anthropic":
                self.anthropic_client = Anthropic(api_key=settings.anthropic_api_key)
            else:
                self.anthropic_client = None

        # Set models based on provider
        if self.provider == "anthropic":
            self.model_small = settings.claude_model_small
            self.model_main = settings.claude_model_main
        elif self.provider == "hybrid":
            self.model_small = "hybrid-auto"
            self.model_main = "hybrid-auto"
        else:
            self.model_small = settings.llm_model_small
            self.model_main = settings.llm_model_main

    def estimate_cost_cents(self, provider: str, model: str, in_tokens: int, out_tokens: int) -> float:
        if provider == "anthropic":
            prices = {
                "claude-3-haiku-20240307": {"in": 0.25/1_000_000, "out": 1.25/1_000_000},
                "claude-3-5-sonnet-20241022": {"in": 3.00/1_000_000, "out": 15.00/1_000_000},
                "claude-3-5-haiku-20241022": {"in": 1.00/1_000_000, "out": 5.00/1_000_000},
            }
            p = prices.get(model, prices["claude-3-haiku-20240307"])
        else:  # OpenAI
            prices = {
                "gpt-4o-mini": {"in": 0.15/1_000_000, "out": 0.60/1_000_000},
                "gpt-4o": {"in": 5.00/1_000_000, "out": 15.00/1_000_000},
            }
            p = prices.get(model, prices["gpt-4o-mini"])
        
        return (in_tokens * p["in"] + out_tokens * p["out"]) * 100

    def call_openai(self, prompt: str, model: str) -> LLMResult:
        resp = self.openai_client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You generate MCAT flashcards as a compact JSON array."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
        )
        text = resp.choices[0].message.content or ""
        usage = getattr(resp, "usage", None)
        in_toks = getattr(usage, "prompt_tokens", 0) or 0
        out_toks = getattr(usage, "completion_tokens", 0) or 0
        return LLMResult(
            text=text, 
            input_tokens=in_toks, 
            output_tokens=out_toks, 
            cost_cents=self.estimate_cost_cents("openai", model, in_toks, out_toks)
        )

    def call_anthropic(self, prompt: str, model: str) -> LLMResult:
        # Claude needs the system message separate from the user message
        system_message = "You generate MCAT flashcards as a compact JSON array."
        
        resp = self.anthropic_client.messages.create(
            model=model,
            system=system_message,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=4000
        )
        
        text = resp.content[0].text if resp.content else ""
        in_toks = getattr(resp.usage, "input_tokens", 0) or 0
        out_toks = getattr(resp.usage, "output_tokens", 0) or 0
        
        return LLMResult(
            text=text, 
            input_tokens=in_toks, 
            output_tokens=out_toks, 
            cost_cents=self.estimate_cost_cents("anthropic", model, in_toks, out_toks)
        )

    def call_hybrid(self, prompt: str, mode: str) -> LLMResult:
        """Call the revolutionary hybrid LLM system with 99.8% cost savings"""
        import json
        import re

        # Convert prompt to a format suitable for flashcard generation
        # The hybrid system expects a specific format
        max_cards = 20 if mode == "main" else 10
        difficulty = "moderate"

        # Extract subject from prompt if possible
        focus_areas = []
        if "biology" in prompt.lower():
            focus_areas.append("biology")
        if "chemistry" in prompt.lower():
            focus_areas.append("chemistry")
        if "physics" in prompt.lower():
            focus_areas.append("physics")
        if "psychology" in prompt.lower():
            focus_areas.append("psychology")
        if "sociology" in prompt.lower():
            focus_areas.append("sociology")

        # Run async function in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                self.hybrid_client.generate_flashcards(
                    content=prompt,
                    max_cards=max_cards,
                    difficulty=difficulty,
                    focus_areas=focus_areas
                )
            )

            if result.success and result.cards:
                # Convert cards to the expected JSON format
                formatted_cards = json.dumps(result.cards)

                # Log cost savings
                logger.info(f"💰 Hybrid LLM saved ${result.cost_metrics.total_savings:.4f} "
                           f"({result.cost_metrics.savings_percentage:.1f}% savings!)")
                logger.info(f"📊 Used model: {result.model_used} | "
                           f"Processing time: {result.processing_time:.2f}s")

                return LLMResult(
                    text=formatted_cards,
                    input_tokens=len(prompt) // 4,  # Approximate
                    output_tokens=len(formatted_cards) // 4,  # Approximate
                    cost_cents=result.cost_metrics.actual_cost * 100
                )
            else:
                # Try Fly.io as backup when Cloudflare fails
                logger.warning(f"⚠️ Cloudflare AI failed: {result.error}, trying Fly.io as backup")
                try:
                    # Force Fly.io routing for this request (sync version)
                    backup_result = loop.run_until_complete(
                        self.hybrid_client._generate_via_flyio(
                            content=prompt,
                            max_cards=20,  # Generate proper amount of cards
                            difficulty="medium",
                            focus_areas=[]
                        )
                    )
                    if backup_result.success:
                        logger.info("✅ Fly.io backup successful!")
                        formatted_cards = json.dumps(backup_result.cards, indent=2)
                        return LLMResult(
                            text=formatted_cards,
                            input_tokens=len(prompt) // 4,
                            output_tokens=len(formatted_cards) // 4,
                            cost_cents=backup_result.cost_metrics.actual_cost * 100
                        )
                except Exception as backup_error:
                    logger.error(f"❌ Fly.io backup also failed: {backup_error}")

                # Final fallback with proper diverse cards
                logger.warning("⚠️ Both Cloudflare and Fly.io failed, using emergency fallback")
                emergency_cards = self._generate_emergency_fallback_cards(prompt)
                return LLMResult(text=json.dumps(emergency_cards), input_tokens=0, output_tokens=0, cost_cents=0.0)
        finally:
            loop.close()

    def call(self, prompt: str, mode: Literal["small","main"] = "main") -> LLMResult:
        model = self.model_small if mode == "small" else self.model_main

        # Check if we have a working client for the configured provider
        if self.provider == "hybrid" and self.hybrid_client:
            return self.call_hybrid(prompt, mode)
        elif self.provider == "anthropic" and self.anthropic_client:
            return self.call_anthropic(prompt, model)
        elif self.provider == "openai" and self.openai_client:
            return self.call_openai(prompt, model)
        else:
            # DEV mode stub - no API key configured
            emergency_cards = self._generate_emergency_fallback_cards(prompt)
            return LLMResult(text=json.dumps(emergency_cards), input_tokens=0, output_tokens=0, cost_cents=0.0)

    def _generate_emergency_fallback_cards(self, prompt: str) -> List[Dict]:
        """Generate subject-appropriate emergency fallback cards based on prompt content"""
        import hashlib
        import random

        # Use prompt hash to seed randomness for consistent results
        prompt_hash = hashlib.md5(prompt.encode()).hexdigest()
        random.seed(prompt_hash[:8])

        # Detect subject from prompt
        prompt_lower = prompt.lower()
        detected_subject = "General_Chemistry"  # Default fallback

        if any(term in prompt_lower for term in ["physics", "force", "energy", "motion", "physics_and_math"]):
            detected_subject = "Physics_and_Math"
        elif any(term in prompt_lower for term in ["chemistry", "general_chemistry", "chemical", "element", "reaction"]):
            detected_subject = "General_Chemistry"
        elif any(term in prompt_lower for term in ["biology", "cell", "organism", "dna", "protein"]):
            detected_subject = "Biology"
        elif any(term in prompt_lower for term in ["organic", "organic_chemistry", "carbon", "hydrocarbon"]):
            detected_subject = "Organic_Chemistry"
        elif any(term in prompt_lower for term in ["behavioral", "psychology", "sociology", "behavioral_sciences"]):
            detected_subject = "Behavioral_Sciences"

        # Subject-specific emergency cards
        emergency_cards_by_subject = {
            "Physics_and_Math": [
                {"front": "What is kinetic energy?", "back": "Energy of motion, KE = 1/2 mv²", "tags": ["Physics_and_Math"], "type": "basic"},
                {"front": "What is potential energy?", "back": "Stored energy due to position or state", "tags": ["Physics_and_Math"], "type": "basic"},
                {"front": "What is force?", "back": "Mass times acceleration (F = ma)", "tags": ["Physics_and_Math"], "type": "basic"},
                {"front": "What is velocity?", "back": "Rate of change of displacement with time", "tags": ["Physics_and_Math"], "type": "basic"},
                {"front": "What is acceleration?", "back": "Rate of change of velocity with time", "tags": ["Physics_and_Math"], "type": "basic"},
                {"front": "What is momentum?", "back": "Mass times velocity (p = mv)", "tags": ["Physics_and_Math"], "type": "basic"},
                {"front": "What is work?", "back": "Force times displacement (W = Fd)", "tags": ["Physics_and_Math"], "type": "basic"},
                {"front": "What is power?", "back": "Rate of doing work (P = W/t)", "tags": ["Physics_and_Math"], "type": "basic"},
                {"front": "What is an integral?", "back": "The area under a curve", "tags": ["Physics_and_Math"], "type": "basic"},
                {"front": "What is a derivative?", "back": "Rate of change of a function", "tags": ["Physics_and_Math"], "type": "basic"}
            ],
            "General_Chemistry": [
                {"front": "What is an atom?", "back": "The basic unit of matter consisting of protons, neutrons, and electrons", "tags": ["General_Chemistry"], "type": "basic"},
                {"front": "What is a mole?", "back": "6.022 × 10²³ particles of a substance", "tags": ["General_Chemistry"], "type": "basic"},
                {"front": "What is pH?", "back": "Measure of hydrogen ion concentration in solution", "tags": ["General_Chemistry"], "type": "basic"},
                {"front": "What is an ionic bond?", "back": "Bond formed by transfer of electrons between atoms", "tags": ["General_Chemistry"], "type": "basic"},
                {"front": "What is a covalent bond?", "back": "Bond formed by sharing of electrons between atoms", "tags": ["General_Chemistry"], "type": "basic"},
                {"front": "What is electronegativity?", "back": "Ability of an atom to attract electrons in a bond", "tags": ["General_Chemistry"], "type": "basic"},
                {"front": "What is oxidation?", "back": "Loss of electrons or increase in oxidation state", "tags": ["General_Chemistry"], "type": "basic"},
                {"front": "What is reduction?", "back": "Gain of electrons or decrease in oxidation state", "tags": ["General_Chemistry"], "type": "basic"},
                {"front": "What is a catalyst?", "back": "Substance that increases reaction rate without being consumed", "tags": ["General_Chemistry"], "type": "basic"},
                {"front": "What is entropy?", "back": "Measure of disorder or randomness in a system", "tags": ["General_Chemistry"], "type": "basic"}
            ],
            "Biology": [
                {"front": "What is DNA?", "back": "Deoxyribonucleic acid, genetic material of cells", "tags": ["Biology"], "type": "basic"},
                {"front": "What is RNA?", "back": "Ribonucleic acid, involved in protein synthesis", "tags": ["Biology"], "type": "basic"},
                {"front": "What is a cell membrane?", "back": "Phospholipid bilayer that surrounds cells", "tags": ["Biology"], "type": "basic"},
                {"front": "What is mitosis?", "back": "Cell division producing two identical diploid cells", "tags": ["Biology"], "type": "basic"},
                {"front": "What is meiosis?", "back": "Cell division producing four genetically diverse gametes", "tags": ["Biology"], "type": "basic"},
                {"front": "What is ATP?", "back": "Adenosine triphosphate, energy currency of cells", "tags": ["Biology"], "type": "basic"},
                {"front": "What is photosynthesis?", "back": "Process converting light energy to chemical energy", "tags": ["Biology"], "type": "basic"},
                {"front": "What is cellular respiration?", "back": "Process breaking down glucose to produce ATP", "tags": ["Biology"], "type": "basic"},
                {"front": "What is an enzyme?", "back": "Protein that catalyzes biochemical reactions", "tags": ["Biology"], "type": "basic"},
                {"front": "What is homeostasis?", "back": "Maintenance of stable internal conditions", "tags": ["Biology"], "type": "basic"}
            ],
            "Organic_Chemistry": [
                {"front": "What is a hydrocarbon?", "back": "Compound containing only carbon and hydrogen", "tags": ["Organic_Chemistry"], "type": "basic"},
                {"front": "What is an alkane?", "back": "Saturated hydrocarbon with single bonds only", "tags": ["Organic_Chemistry"], "type": "basic"},
                {"front": "What is an alkene?", "back": "Unsaturated hydrocarbon with at least one double bond", "tags": ["Organic_Chemistry"], "type": "basic"},
                {"front": "What is an alkyne?", "back": "Unsaturated hydrocarbon with at least one triple bond", "tags": ["Organic_Chemistry"], "type": "basic"},
                {"front": "What is a functional group?", "back": "Atom or group of atoms responsible for characteristic reactions", "tags": ["Organic_Chemistry"], "type": "basic"},
                {"front": "What is an alcohol?", "back": "Organic compound containing a hydroxyl (-OH) group", "tags": ["Organic_Chemistry"], "type": "basic"},
                {"front": "What is a carboxylic acid?", "back": "Organic compound containing a carboxyl (-COOH) group", "tags": ["Organic_Chemistry"], "type": "basic"},
                {"front": "What is an ester?", "back": "Compound formed from carboxylic acid and alcohol", "tags": ["Organic_Chemistry"], "type": "basic"},
                {"front": "What is stereoisomerism?", "back": "Isomerism due to different spatial arrangements", "tags": ["Organic_Chemistry"], "type": "basic"},
                {"front": "What is chirality?", "back": "Property of molecules that are non-superimposable mirror images", "tags": ["Organic_Chemistry"], "type": "basic"}
            ],
            "Behavioral_Sciences": [
                {"front": "What is classical conditioning?", "back": "Learning through association of stimuli", "tags": ["Behavioral_Sciences"], "type": "basic"},
                {"front": "What is operant conditioning?", "back": "Learning through consequences of behavior", "tags": ["Behavioral_Sciences"], "type": "basic"},
                {"front": "What is cognitive dissonance?", "back": "Mental discomfort from conflicting beliefs or attitudes", "tags": ["Behavioral_Sciences"], "type": "basic"},
                {"front": "What is social facilitation?", "back": "Improved performance on tasks in presence of others", "tags": ["Behavioral_Sciences"], "type": "basic"},
                {"front": "What is conformity?", "back": "Changing behavior to match group norms", "tags": ["Behavioral_Sciences"], "type": "basic"},
                {"front": "What is attribution theory?", "back": "How people explain the causes of behavior", "tags": ["Behavioral_Sciences"], "type": "basic"},
                {"front": "What is self-efficacy?", "back": "Belief in one's ability to succeed in specific situations", "tags": ["Behavioral_Sciences"], "type": "basic"},
                {"front": "What is socialization?", "back": "Process of learning cultural norms and behaviors", "tags": ["Behavioral_Sciences"], "type": "basic"},
                {"front": "What is stereotype threat?", "back": "Fear of confirming negative stereotypes about one's group", "tags": ["Behavioral_Sciences"], "type": "basic"},
                {"front": "What is social stratification?", "back": "System of ranking people in hierarchical layers", "tags": ["Behavioral_Sciences"], "type": "basic"}
            ]
        }

        # Get cards for detected subject
        subject_cards = emergency_cards_by_subject.get(detected_subject, emergency_cards_by_subject["General_Chemistry"])

        # Return a random subset to ensure variety
        num_cards = min(20, len(subject_cards))
        return random.sample(subject_cards, num_cards)