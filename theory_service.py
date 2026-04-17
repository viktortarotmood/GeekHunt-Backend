import os
import json
from typing import Dict, Any, List
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage
from models import Theory

load_dotenv()


class TheoryService:
    def __init__(self):
        self.api_key = os.environ.get('CLAUDE_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
    
    async def generate_theory(self, vision_data: Dict[str, Any], matches: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate plot theory based on visual analysis and comic matches
        """
        try:
            # Create summary of matches
            matches_summary = "\n".join([
                f"- {m['comic']['title']} ({m['comic']['year']}): {m['comic']['synopsis']}"
                for m in matches[:3]
            ])
            
            theory_prompt = f"""Based on this visual analysis and comic book references, generate a plot theory.

VISUAL ANALYSIS:
{json.dumps(vision_data, indent=2)}

MATCHED COMIC REFERENCES:
{matches_summary if matches_summary else "No direct comic matches found."}

Generate a theory in JSON format:
{{
    "theory_title": "Short catchy title for the theory",
    "theory_summary": "2-3 sentence summary",
    "evidence": [
        "Evidence point 1 from visual analysis",
        "Evidence point 2 from comic references"
    ],
    "predictions": [
        "Prediction about plot/character development"
    ],
    "probability": 0.75,
    "connected_storylines": ["Comic arc 1", "Movie reference"],
    "fan_theory_type": "Character Development / Easter Egg / Plot Prediction"
}}

Return ONLY valid JSON, no markdown."""

            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"theory_{hash(json.dumps(vision_data)[:100])}",
                system_message="You are an expert in comic book lore and cinematic storytelling. Create compelling, evidence-based theories."
            ).with_model("anthropic", "claude-sonnet-4-5-20250929")
            
            user_message = UserMessage(text=theory_prompt)
            response = await chat.send_message(user_message)
            
            # Parse JSON
            cleaned_response = response.strip()
            if cleaned_response.startswith('```'):
                lines = cleaned_response.split('\n')
                cleaned_response = '\n'.join([l for l in lines if not l.startswith('```')])
            
            theory_data = json.loads(cleaned_response)
            
            # Validate with Pydantic
            theory = Theory(**theory_data)
            return theory.dict()
            
        except Exception as e:
            print(f"Theory generation error: {e}")
            # Return fallback theory
            return {
                "theory_title": "Analysis Complete",
                "theory_summary": "Based on the visual elements detected, this appears to be from a comic book or cinematic universe.",
                "evidence": ["Visual analysis completed"],
                "predictions": ["Further analysis may reveal additional connections"],
                "probability": 0.5,
                "connected_storylines": [],
                "fan_theory_type": "General Analysis"
            }
    
    def update_api_key(self, new_key: str):
        """Update the API key"""
        self.api_key = new_key
        os.environ['CLAUDE_API_KEY'] = new_key
