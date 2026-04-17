import os
import base64
import json
from typing import Dict, Any
from dotenv import load_dotenv
from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent
from models import VisionAnalysis

load_dotenv()


class VisionService:
    def __init__(self):
        self.api_key = os.environ.get('CLAUDE_API_KEY') or os.environ.get('EMERGENT_LLM_KEY')
        if not self.api_key:
            print("Warning: No API key found. Vision analysis will fail.")
    
    async def analyze_image(self, image_base64: str) -> Dict[str, Any]:
        """
        Analyze image using Claude Vision API
        Returns structured vision analysis
        """
        try:
            # Create Claude Vision chat
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"vision_{hash(image_base64[:100])}",
                system_message="You are an expert visual analyst specializing in comic books, movies, and cinematic content. Analyze images in extreme detail."
            ).with_model("anthropic", "claude-sonnet-4-5-20250929")
            
            # Create prompt for structured analysis
            analysis_prompt = """Analyze this image in extreme detail for comic book and cinematic references.

Return ONLY a valid JSON object with this exact structure:
{
    "characters": [
        {"name": "character name", "costume": "costume description", "confidence": 0.95}
    ],
    "costumes_and_suits": [
        {"name": "suit name", "description": "detailed description", "confidence": 0.90}
    ],
    "symbols_and_logos": [
        {"symbol": "symbol name", "location": "where in image", "confidence": 0.85}
    ],
    "settings": [
        {"location": "location name", "time_of_day": "day/night/etc", "atmosphere": "mood description"}
    ],
    "text_on_screen": ["any visible text"],
    "cgi_anomalies": [
        {"type": "anomaly type", "description": "what you see", "confidence": 0.70}
    ],
    "visual_references": [
        {"reference": "comic/movie reference", "details": "specific details"}
    ],
    "overall_analysis": "brief summary of what you see"
}

Be specific about costume details, colors, logos, and any comic book or movie references you can identify.
If you don't detect something, use an empty array []. For confidence, use 0.0 to 1.0.
Return ONLY the JSON, no markdown, no explanation."""

            # Create message with image
            image_content = ImageContent(image_base64=image_base64)
            user_message = UserMessage(
                text=analysis_prompt,
                file_contents=[image_content]
            )
            
            # Get response
            response = await chat.send_message(user_message)
            
            # Clean and parse JSON
            cleaned_response = response.strip()
            if cleaned_response.startswith('```'):
                lines = cleaned_response.split('\n')
                cleaned_response = '\n'.join([l for l in lines if not l.startswith('```')])
            
            vision_data = json.loads(cleaned_response)
            
            # Validate with Pydantic model
            analysis = VisionAnalysis(**vision_data)
            return analysis.dict()
            
        except Exception as e:
            print(f"Vision analysis error: {e}")
            raise Exception(f"Failed to analyze image: {str(e)}")
    
    def update_api_key(self, new_key: str):
        """Update the API key"""
        self.api_key = new_key
        # Also update environment variable
        os.environ['CLAUDE_API_KEY'] = new_key
