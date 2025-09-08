from dataclasses import dataclass
from typing import Literal
from .settings import get_settings

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

try:
    from anthropic import Anthropic
except Exception:
    Anthropic = None

settings = get_settings()

@dataclass
class LLMResult:
    text: str
    input_tokens: int
    output_tokens: int
    cost_cents: float

class LLMService:
    def __init__(self):
        self.provider = settings.llm_provider.lower()
        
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

    def call(self, prompt: str, mode: Literal["small","main"] = "main") -> LLMResult:
        model = self.model_small if mode == "small" else self.model_main
        
        # Check if we have a working client for the configured provider
        if self.provider == "anthropic" and self.anthropic_client:
            return self.call_anthropic(prompt, model)
        elif self.provider == "openai" and self.openai_client:
            return self.call_openai(prompt, model)
        else:
            # DEV mode stub - no API key configured
            text = "[{\"front\":\"What is ATP?\",\"back\":\"Energy currency of the cell.\",\"tags\":[\"Bio 1A\"],\"type\":\"basic\"}]"
            return LLMResult(text=text, input_tokens=0, output_tokens=0, cost_cents=0.0)