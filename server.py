from fastapi import FastAPI, HTTPException, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
import os
import base64
from datetime import datetime
from typing import List, Optional
from dotenv import load_dotenv
import httpx
import json

load_dotenv()

from database import init_db, scans_collection, comic_refs_collection
from models import (
    ScanImageRequest, ScanURLRequest, ApiKeyUpdate,
    VisionAnalysis, ScanResult
)
from vision_service import VisionService
from comic_service import ComicService
from theory_service import TheoryService
from video_service import VideoService
from gemini_service import router as gemini_router
from deep_video_service import router as deep_video_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Initializing LoreHunter AI...")
    await init_db()
    print("LoreHunter AI ready!")
    yield
    # Shutdown
    print("Shutting down...")


app = FastAPI(
    title="LoreHunter AI",
    description="Analyze cinematic content for comic book parallels and easter eggs",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Services
vision_service = VisionService()
comic_service = ComicService()
theory_service = TheoryService()
video_service = VideoService()

# Include routers
app.include_router(gemini_router)
app.include_router(deep_video_router)


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "LoreHunter AI"}


@app.post("/api/comics/match")
async def match_comics(request: dict):
    """
    Match vision data to comic database (no AI required)
    """
    try:
        vision_data = request.get('vision_data', {})
        matches = await comic_service.match_comics(vision_data)
        
        return {
            "success": True,
            "matches": matches
        }
    except Exception as e:
        print(f"Comic matching error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/scans/save")
async def save_scan(request: dict):
    """
    Save scan result to database
    """
    try:
        scan_data = {
            "scan_type": request.get('scan_type', 'image'),
            "timestamp": datetime.utcnow(),
            "vision_analysis": request.get('vision_analysis'),
            "comic_matches": request.get('comic_matches', []),
            "theory": request.get('theory'),
            "video_url": request.get('video_url'),
            "frame_count": request.get('frame_count', 1)
        }
        
        result = await scans_collection.insert_one(scan_data)
        scan_data["_id"] = str(result.inserted_id)
        
        return {
            "success": True,
            "scan_id": str(result.inserted_id),
            "scan": scan_data
        }
    except Exception as e:
        print(f"Save scan error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/scan/image")
async def scan_image(request: ScanImageRequest):
    """
    Analyze a single image for comic book references
    """
    try:
        # 1. Vision analysis
        vision_data = await vision_service.analyze_image(request.image_base64)
        
        # 2. Comic matching
        matches = await comic_service.match_comics(vision_data)
        
        # 3. Theory generation
        theory = await theory_service.generate_theory(vision_data, matches)
        
        # 4. Save scan result
        scan_result = {
            "scan_type": "image",
            "timestamp": datetime.utcnow(),
            "vision_analysis": vision_data,
            "comic_matches": matches,
            "theory": theory,
            "frame_count": 1
        }
        
        result = await scans_collection.insert_one(scan_result)
        scan_result["_id"] = str(result.inserted_id)
        
        return {
            "success": True,
            "scan_id": str(result.inserted_id),
            "data": scan_result
        }
        
    except Exception as e:
        print(f"Scan image error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/scan/url")
async def scan_url(request: ScanURLRequest):
    """
    Analyze video URL and extract frames for analysis
    """
    try:
        # 1. Extract frames
        frames = await video_service.extract_frames_from_url(request.url, request.max_frames)
        
        if not frames:
            raise Exception("No frames could be extracted from video")
        
        # 2. Analyze first frame (or aggregate multiple frames)
        # For simplicity, analyzing the middle frame
        middle_frame_idx = len(frames) // 2
        frame_base64, frame_num = frames[middle_frame_idx]
        
        vision_data = await vision_service.analyze_image(frame_base64)
        
        # 3. Comic matching
        matches = await comic_service.match_comics(vision_data)
        
        # 4. Theory generation
        theory = await theory_service.generate_theory(vision_data, matches)
        
        # 5. Save scan result
        scan_result = {
            "scan_type": "video",
            "timestamp": datetime.utcnow(),
            "video_url": request.url,
            "frame_count": len(frames),
            "vision_analysis": vision_data,
            "comic_matches": matches,
            "theory": theory
        }
        
        result = await scans_collection.insert_one(scan_result)
        scan_result["_id"] = str(result.inserted_id)
        
        return {
            "success": True,
            "scan_id": str(result.inserted_id),
            "frames_extracted": len(frames),
            "data": scan_result
        }
        
    except Exception as e:
        print(f"Scan URL error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/history")
async def get_history():
    """
    Get scan history
    """
    try:
        scans = await scans_collection.find().sort("timestamp", -1).limit(50).to_list(length=50)
        
        # Convert ObjectId to string
        for scan in scans:
            scan["_id"] = str(scan["_id"])
        
        return {
            "success": True,
            "scans": scans
        }
    except Exception as e:
        print(f"Get history error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/history/{scan_id}")
async def get_scan(scan_id: str):
    """
    Get specific scan result
    """
    try:
        from bson import ObjectId
        
        scan = await scans_collection.find_one({"_id": ObjectId(scan_id)})
        
        if not scan:
            raise HTTPException(status_code=404, detail="Scan not found")
        
        scan["_id"] = str(scan["_id"])
        
        return {
            "success": True,
            "scan": scan
        }
    except Exception as e:
        print(f"Get scan error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/comics")
async def get_comics():
    """
    Get all comic references in database
    """
    try:
        comics = await comic_refs_collection.find().to_list(length=100)
        
        for comic in comics:
            comic["_id"] = str(comic["_id"])
        
        return {
            "success": True,
            "comics": comics
        }
    except Exception as e:
        print(f"Get comics error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/proxy-image")
async def proxy_image(url: str = Query(..., description="URL of the image to proxy")):
    """
    Proxy external images to avoid CORS issues
    Implements timeouts, size limits, and safe headers
    """
    try:
        # Validate URL scheme
        if not url.startswith(('http://', 'https://')):
            raise HTTPException(status_code=400, detail="Invalid URL scheme. Must be http or https")
        
        # Security: Block internal network requests
        blocked_hosts = ['localhost', '127.0.0.1', '0.0.0.0', '10.', '172.16.', '192.168.']
        if any(host in url.lower() for host in blocked_hosts):
            raise HTTPException(status_code=400, detail="Access to internal network is not allowed")
        
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            # Fetch the image with size limit (10MB max)
            response = await client.get(url, headers={
                'User-Agent': 'LoreHunterAI/1.0 (Image Proxy Service)'
            })
            
            # Check response status
            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to fetch image: HTTP {response.status_code}"
                )
            
            # Check content length (10MB limit)
            content_length = response.headers.get('content-length')
            if content_length and int(content_length) > 10 * 1024 * 1024:
                raise HTTPException(status_code=413, detail="Image too large (max 10MB)")
            
            # Validate content type
            content_type = response.headers.get('content-type', 'image/jpeg')
            if not content_type.startswith('image/'):
                raise HTTPException(status_code=400, detail="URL does not point to an image")
            
            # Stream the response
            return StreamingResponse(
                iter([response.content]),
                media_type=content_type,
                headers={
                    'Cache-Control': 'public, max-age=86400',  # Cache for 24 hours
                    'Access-Control-Allow-Origin': '*'
                }
            )
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Image fetch timed out")
    except httpx.RequestError as e:
        print(f"Proxy image request error: {e}")
        raise HTTPException(status_code=502, detail=f"Failed to fetch image: {str(e)}")
    except Exception as e:
        print(f"Proxy image error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/search-poster")
async def search_poster(request: dict):
    """
    Use Emergent LLM to search for reliable poster URLs
    Accepts: { "title": "Movie/Series Title", "year": "2023" (optional) }
    Returns: { "success": true, "poster_url": "...", "source": "..." }
    """
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        title = request.get('title')
        year = request.get('year')
        
        if not title:
            raise HTTPException(status_code=400, detail="Title is required")
        
        api_key = os.getenv('EMERGENT_LLM_KEY')
        if not api_key:
            raise HTTPException(status_code=500, detail="API key not configured")
        
        # Construct search prompt
        search_query = f"{title}"
        if year:
            search_query += f" ({year})"
        
        prompt = f"""Find a reliable, high-quality poster image URL for: {search_query}

Requirements:
1. The URL must be a direct link to an image file (jpg, png, webp)
2. Prefer official sources: Wikipedia, IMDb, TMDB, or official movie databases
3. URL must be publicly accessible (no authentication required)
4. Return ONLY a valid, working image URL

Search the web and provide the best poster URL you can find.

Respond in JSON format:
{{
    "poster_url": "https://...",
    "source": "Wikipedia/IMDb/TMDB/etc",
    "confidence": "High/Medium/Low"
}}

If you cannot find a reliable poster URL, respond with:
{{
    "poster_url": null,
    "source": null,
    "confidence": "None"
}}"""
        
        # Use Gemini via Emergent LLM
        chat = LlmChat(
            provider='google',
            model='gemini-1.5-flash-latest',
            api_key=api_key
        )
        
        response = chat.send([UserMessage(content=prompt)])
        response_text = response.strip()
        
        # Parse JSON response
        # Remove markdown code blocks if present
        if '```json' in response_text:
            response_text = response_text.split('```json')[1].split('```')[0].strip()
        elif '```' in response_text:
            response_text = response_text.split('```')[1].split('```')[0].strip()
        
        result = json.loads(response_text)
        
        poster_url = result.get('poster_url')
        source = result.get('source', 'AI Search')
        confidence = result.get('confidence', 'Unknown')
        
        if poster_url and poster_url.startswith(('http://', 'https://')):
            # Verify the URL is accessible
            async with httpx.AsyncClient(timeout=5.0) as client:
                try:
                    head_response = await client.head(poster_url)
                    if head_response.status_code == 200:
                        return {
                            "success": True,
                            "poster_url": poster_url,
                            "source": source,
                            "confidence": confidence
                        }
                except:
                    pass
        
        # No valid URL found
        return {
            "success": False,
            "poster_url": None,
            "source": None,
            "message": "No reliable poster URL found"
        }
        
    except json.JSONDecodeError as e:
        print(f"Failed to parse LLM response: {e}")
        return {
            "success": False,
            "poster_url": None,
            "message": "Failed to parse search results"
        }
    except Exception as e:
        print(f"Search poster error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
