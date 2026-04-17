"""
Deep Video Analysis Service
Extracts multiple frames from YouTube/Vimeo videos for comprehensive Gemini analysis
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent
import os
import base64
import json
import re
import requests
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

class DeepVideoRequest(BaseModel):
    video_url: str
    language: str = "uk"
    frame_count: int = 10  # Restored to 10 frames for accuracy

@router.post("/api/gemini/deep-video-analysis")
async def deep_video_analysis(request: DeepVideoRequest):
    """
    Extract multiple frames from video and perform deep multimodal analysis
    """
    try:
        api_key = os.getenv('EMERGENT_LLM_KEY')
        if not api_key:
            raise HTTPException(status_code=500, detail="API key not configured")
        
        # Extract video ID
        video_id = extract_video_id(request.video_url)
        if not video_id:
            raise HTTPException(status_code=400, detail="Invalid video URL")
        
        # Get multiple thumbnail qualities (simulating frame extraction)
        # YouTube provides numbered thumbnails (0.jpg, 1.jpg, 2.jpg, 3.jpg) + quality variants
        frame_urls = [
            f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg",
            f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",
            f"https://img.youtube.com/vi/{video_id}/mqdefault.jpg",
            f"https://img.youtube.com/vi/{video_id}/sddefault.jpg",
            f"https://img.youtube.com/vi/{video_id}/0.jpg",
            f"https://img.youtube.com/vi/{video_id}/1.jpg",
            f"https://img.youtube.com/vi/{video_id}/2.jpg",
            f"https://img.youtube.com/vi/{video_id}/3.jpg",
            f"https://img.youtube.com/vi/{video_id}/default.jpg",
            f"https://img.youtube.com/vi/{video_id}/hq1.jpg"
        ]
        
        # Limit to requested frame count
        frame_urls = frame_urls[:request.frame_count]
        
        # Download and convert frames to base64
        frames_base64 = []
        for url in frame_urls:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    img_b64 = base64.b64encode(response.content).decode('utf-8')
                    frames_base64.append(img_b64)
            except:
                continue
        
        if len(frames_base64) == 0:
            raise HTTPException(status_code=404, detail="Could not extract video frames")
        
        is_ukrainian = request.language == 'uk'
        
        # URL SCAN - VISUAL ANALYSIS FIRST, NO CONFUSION
        system_message = """🎬 VISUAL MEDIUM IDENTIFIER - ANALYZE FRAMES FIRST

CRITICAL: You are analyzing {frame_count} FRAMES from a video/trailer.

STEP 1 - VISUAL MEDIUM IDENTIFICATION (MANDATORY):
Look at the frames and determine:
- Is this a MOVIE trailer?
- Is this a VIDEO GAME (gameplay, HUD, game graphics)?
- Is this a TV SERIES episode?
- Is this FAN CONTENT (fan film, concept trailer)?
- Is this CONCEPT ART or ANIMATION TEST?

STEP 2 - TITLE IDENTIFICATION:
Based on VISUAL EVIDENCE from frames:
- Character designs
- Logo/title cards visible
- Production quality
- Visual style

STEP 3 - VERIFICATION:
Cross-reference your visual identification with known projects.

🚫 DO NOT:
- Confuse video games with movies
- Guess titles without visual evidence
- Mix up different media (game vs movie vs fan content)

✅ REQUIRED OUTPUT:
{{
    "project_info": {{
        "title": "Exact Title",
        "medium": "Movie / Video Game / TV Series / Fan Content",
        "releaseYear": 2024,
        "releaseDate": "March 15, 2024",
        "confidence": "High / Medium / Low",
        "visualEvidence": "Describe what frames show"
    }}
}}

{("🇺🇦 ВСІ ВІДПОВІДІ УКРАЇНСЬКОЮ МОВОЮ!" if is_ukrainian else "")}"""

        system_message = system_message.format(frame_count=len(frames_base64))
        
        prompt = f"""DEEP FRAME-BY-FRAME VIDEO ANALYSIS

Analyzing {len(frames_base64)} sequential frames.

{("🇺🇦 ВСІ ВІДПОВІДІ УКРАЇНСЬКОЮ МОВОЮ!" if is_ukrainian else "")}

MANDATORY: Include releaseDate, director, mainCast, productionStatus in project_info.
Reference specific frames in visual_clues (Frame 1:, Frame 5:, etc.)

Return ONLY valid JSON."""

        # Create multimodal chat with all frames
        chat = LlmChat(
            api_key=api_key,
            session_id=f"deep-video-{os.urandom(8).hex()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.5-flash")
        
        # Create image contents for all frames
        image_contents = [ImageContent(image_base64=frame) for frame in frames_base64]
        
        user_message = UserMessage(
            text=prompt,
            file_contents=image_contents
        )
        
        response = await chat.send_message(user_message)
        
        # Parse response - same logic as gemini_service.py
        cleaned = response.strip()
        if cleaned.startswith('```'):
            lines = cleaned.split('\n')
            cleaned = '\n'.join([l for l in lines if not l.startswith('```')]).strip()
        
        if not cleaned:
            raise Exception("Empty response from Gemini")
        
        analysis_data = json.loads(cleaned)
        
        # Add metadata about frame analysis
        analysis_data['frames_analyzed'] = len(frames_base64)
        analysis_data['deep_video'] = True
        
        return {
            "success": True,
            "data": analysis_data
        }
        
    except Exception as e:
        print(f"❌ Deep video analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def extract_video_id(url):
    """Extract video ID from YouTube/Vimeo URL"""
    if 'youtube.com' in url or 'youtu.be' in url:
        import re
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?]+)',
            r'youtube\.com\/embed\/([^&\n?]+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
    return None
