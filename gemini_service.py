"""
Google Gemini 1.5 Flash Vision Service for LoreHunter AI
HARDCORE comic book lore detective
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent
from dotenv import load_dotenv
import os
import json

load_dotenv()

router = APIRouter()

class ImageAnalysisRequest(BaseModel):
    image_base64: str
    language: str = "uk"  # Default Ukrainian

class TheoryRequest(BaseModel):
    vision_data: dict
    language: str = "uk"

def get_language_name(code):
    languages = {
        'en': 'English',
        'uk': 'Ukrainian (українська мова)',
        'de': 'German (Deutsch)',
        'fr': 'French (Français)',
        'zh': 'Chinese (中文)',
        'ko': 'Korean (한국어)',
        'ja': 'Japanese (日本語)',
        'tr': 'Turkish (Türkçe)',
        'pl': 'Polish (Polski)',
        'pt': 'Portuguese (Português)',
        'es': 'Spanish (Español)',
        'it': 'Italian (Italiano)'
    }
    return languages.get(code, 'Ukrainian (українська мова)')

@router.post("/api/gemini/analyze-image")
async def analyze_image(request: ImageAnalysisRequest):
    try:
        api_key = os.getenv('EMERGENT_LLM_KEY')
        if not api_key:
            raise HTTPException(status_code=500, detail="API key not configured")
        
        is_ukrainian = request.language == 'uk'
        
        # ZERO-GUESSING POLICY - ELITE ARCHIVIST
        system_message = """🎯 ELITE ARCHIVIST - ZERO GUESSING POLICY

YOU ARE AN ELITE ARCHIVIST WITH PERFECT KNOWLEDGE.

⚠️ ZERO-GUESSING MANDATE - ABSOLUTELY FORBIDDEN TO GUESS:
- Episode numbers
- Season numbers  
- Episode titles
- Release dates

✅ IF YOU IDENTIFY A SPECIFIC SCENE:
Example: "Loki turning Peter Parker into a pig"
→ YOU KNOW THIS IS: Ultimate Spider-Man (2012) Season 1, Episode 20 "Run Pig Run"
→ YOU MUST PROVIDE: 
   {
       "season": 1,
       "episode_number": 20,
       "episode_title": "Run Pig Run",
       "exactEpisode": "S01E20: Run Pig Run",
       "confidence": "High"
   }

🚫 IF UNCERTAIN:
→ DO NOT write "Season 3" or guess any number
→ WRITE: "Unable to determine exact episode"
→ PROVIDE: Scene description only

VERIFIED EXAMPLES (USE THESE AS REFERENCE):
1. Peter as pig/Spider-Ham by Loki → Ultimate Spider-Man S01E20 "Run Pig Run"
2. Black suit storyline → Multiple shows, must specify which based on animation style
3. Green Goblin origin → Varies by series, need visual style confirmation

STRICT JSON FORMAT:
{{
    "project_info": {{
        "title": "Ultimate Spider-Man",
        "season": 1 OR null,
        "episode_number": 20 OR null,
        "episode_title": "Run Pig Run" OR null,
        "exactEpisode": "S01E20: Run Pig Run" OR "Unable to determine",
        "confidence": "High / Medium / Low",
        "sceneDescription": "Peter transformed into pig by Loki's spell"
    }}
}}

{("🇺🇦 ВСІ ВІДПОВІДІ УКРАЇНСЬКОЮ МОВОЮ!" if is_ukrainian else "")}"""

        ukr_example = """
{
    "project_info": {
        "title": "Людина-Павук: Додому шляху немає",
        "release_year": 2021,
        "source_type": "Фільм",
        "exact_episode": null,
        "season": null,
        "episode_number": null,
        "status": "Завершено",
        "country": "США",
        "poster_url": "https://image.tmdb.org/t/p/w500/1g0dhYtq4irTY1GPXvft6k4YLjm.jpg",
        "imdb_id": "tt10872600",
        "universe": "Marvel Cinematic Universe (MCU)"
    },
    "related_projects": [
        {"title": "Людина-Павук: Далеко від дому", "year": 2019, "type": "Фільм", "relation": "Попередній фільм"},
        {"title": "Amazing Spider-Man #546-548", "year": 2008, "type": "Комікс", "relation": "Джерело натхнення"},
        {"title": "Людина-Павук: Freshman Year", "year": 2024, "type": "Анімаційний серіал", "relation": "Спін-оф"}
    ],
    "characters": [
        {"name": "Пітер Паркер / Людина-Павук", "actor": "Том Холланд", "costume": "Інтегрований костюм"}
    ],
    "visual_facts": [
        "Золотий павук на грудях = технологія Старка",
        "Червоно-чорна схема костюма",
        "Нью-Йорк, дахи будівель, нічна сцена",
        "Містична атмосфера"
    ],
    "easter_eggs": [
        {"fact": "Золотий павук вказує на пост-Endgame еру", "reference": "Avengers: Endgame (2019)"},
        {"fact": "Червоно-чорна схема нагадує Superior Spider-Man", "reference": "Superior Spider-Man #1 (2013)"}
    ],
    "predictions": [
        "Пітер зіткнеться з наслідками мультивсесвітнього прориву. MJ втратила спогади.",
        "Можлива поява Майлза Моралеса у Phase 6 MCU.",
        "Зв'язок з майбутнім проєктом Secret Wars."
    ],
    "deep_lore": "Інтегрований костюм з'явився після подій Avengers: Endgame. Золотий павук символізує спадщину Тоні Старка. Червоно-чорна схема відсилає до Superior Spider-Man arc з коміксів, де Отто Октавіус контролював тіло Пітера.",
    "probability": 0.92,
    "connected_storylines": ["Spider-Man: No Way Home (2021)", "Amazing Spider-Man #546", "Superior Spider-Man #1"]
}
"""
        
        en_example = """
{
    "project_info": {
        "title": "Spider-Man: No Way Home",
        "release_year": 2021,
        "source_type": "Movie",
        "exact_episode": null,
        "season": null,
        "episode_number": null,
        "status": "Completed",
        "country": "USA",
        "poster_url": "https://image.tmdb.org/t/p/w500/1g0dhYtq4irTY1GPXvft6k4YLjm.jpg",
        "imdb_id": "tt10872600",
        "universe": "Marvel Cinematic Universe (MCU)"
    },
    "related_projects": [
        {"title": "Spider-Man: Far From Home", "year": 2019, "type": "Movie", "relation": "Prequel"},
        {"title": "Amazing Spider-Man #546-548", "year": 2008, "type": "Comic", "relation": "Inspiration"},
        {"title": "Spider-Man: Freshman Year", "year": 2024, "type": "Animated Series", "relation": "Spin-off"}
    ],
    "characters": [
        {"name": "Peter Parker / Spider-Man", "actor": "Tom Holland", "costume": "Integrated Suit"}
    ],
    "visual_facts": [
        "Gold spider on chest = Stark tech",
        "Red-black suit color scheme",
        "New York City rooftops, night scene",
        "Mystical atmosphere"
    ],
    "easter_eggs": [
        {"fact": "Gold spider indicates post-Endgame era", "reference": "Avengers: Endgame (2019)"},
        {"fact": "Red-black scheme echoes Superior Spider-Man", "reference": "Superior Spider-Man #1 (2013)"}
    ],
    "predictions": [
        "Peter will face consequences of multiverse breach. MJ lost her memories.",
        "Possible Miles Morales introduction in MCU Phase 6.",
        "Connection to upcoming Secret Wars project."
    ],
    "deep_lore": "Integrated Suit appeared after Avengers: Endgame events. Gold spider symbolizes Tony Stark's legacy. Red-black scheme references Superior Spider-Man arc from comics where Otto Octavius controlled Peter's body.",
    "probability": 0.92,
    "connected_storylines": ["Spider-Man: No Way Home (2021)", "Amazing Spider-Man #546", "Superior Spider-Man #1"]
}
"""

        prompt = f"""🔴 ANALYZE THIS IMAGE - BE SPECIFIC!

{("🇺🇦 ВІДПОВІДАЙ УКРАЇНСЬКОЮ!" if is_ukrainian else "")}

WHAT TO DETECT:
1. **PROJECT INFO** (MANDATORY - NEVER LEAVE BLANK):
   - Title (exact name with year)
   - Release Year
   - Source Type: Movie / TV Series / Animated Series / Comic / Video Game
   - Season & Episode: MUST identify even if 70% sure (use character models, animation style, costumes)
   - Status: Ongoing / Completed / Cancelled
   - Country of origin
   - Poster URL (if available)
   - Universe (MCU, DCEU, Ultimate Spider-Man Universe, etc.)

2. **RELATED PROJECTS** (sequels, prequels, tie-ins) - 3-5 items minimum

3. **VISUAL FACTS** (BULLET POINTS ONLY - NO PARAGRAPHS):
   - Each fact MAX 1 sentence
   - Hard visual observations
   - Character costumes
   - Setting details
   - Symbols and logos

4. **EASTER EGGS** (fact + reference + significance):
   - What it is (1 sentence)
   - Where it's from (reference)
   - Why it matters (1 sentence)

5. **PREDICTIONS** (MAX 3 SENTENCES EACH):
   - Each prediction: 2-3 sentences MAXIMUM
   - Future story implications
   - Character fate theories
   - Universe connections

6. **DEEP LORE** (3-4 SENTENCES TOTAL - NOT PER POINT):
   - Total word count: 60-80 words MAX
   - Background context only
   - Comic/source material connections

🚫 NO FILLER TEXT - BULLET POINTS ONLY - MAX 3 SENTENCES PER PREDICTION

🚫 FORBIDDEN:
- "Insufficient data"
- "Unable to determine"
- "Generic superhero"

Return ONLY valid JSON {("українською" if is_ukrainian else "")}:

{(ukr_example if is_ukrainian else en_example)}"""

        # Initialize Gemini chat
        chat = LlmChat(
            api_key=api_key,
            session_id=f"lorehunter-vision-{os.urandom(8).hex()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.5-flash")
        
        # Create image content
        image_content = ImageContent(image_base64=request.image_base64)
        
        # Send message with image
        user_message = UserMessage(
            text=prompt,
            file_contents=[image_content]
        )
        
        print(f"🎯 Sending image to Gemini (size: {len(request.image_base64)} bytes)")
        response = await chat.send_message(user_message)
        print(f"✅ Gemini response received (length: {len(response)} chars)")
        
        # Clean and parse response
        cleaned = response.strip()
        if cleaned.startswith('```'):
            lines = cleaned.split('\n')
            cleaned = '\n'.join([l for l in lines if not l.startswith('```')]).strip()
        
        if not cleaned:
            print("❌ ERROR: Empty response from Gemini")
            raise Exception("Empty response from Gemini API")
        
        print(f"🔍 Parsing JSON response...")
        vision_data = json.loads(cleaned)
        print(f"✅ Successfully parsed vision data")
        return {"success": True, "data": vision_data}
        
    except json.JSONDecodeError as e:
        print(f"❌ JSON PARSE ERROR: {str(e)}")
        print(f"❌ Raw response: {response[:500] if 'response' in locals() else 'No response'}")
        raise HTTPException(status_code=500, detail=f"JSON parse error: {str(e)}")
    except Exception as e:
        print(f"❌ GEMINI ANALYSIS ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        print(f"❌ Full traceback:\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {str(e)}")

@router.post("/api/gemini/generate-theory")
async def generate_theory(request: TheoryRequest):
    try:
        api_key = os.getenv('EMERGENT_LLM_KEY')
        if not api_key:
            raise HTTPException(status_code=500, detail="API key not configured")
        
        is_ukrainian = request.language == 'uk'
        
        system_message = """🌌 SUPREME ARCHIVIST - DEEP LORE THEORY GENERATION

YOU MUST CREATE:
1. **IDENTIFIED SOURCE** section with full metadata
2. **EASTER EGGS** - Hidden references, background details, symbolic connections
3. **DEEP LORE THEORIES** - 3-4 FULL PARAGRAPHS connecting to:
   - Classic comic arcs (Amazing Fantasy #15, Dark Phoenix Saga, etc.)
   - Multiverse implications
   - Character development across media
   - Fan theories and speculation
   - Connections to upcoming releases

MANDATORY ELEMENTS:
- Mention specific character names (Peter Parker, Mephisto, Uncle Ben, Mary Jane, Bruce Wayne, etc.)
- Reference EXACT comic issues or episodes
- Connect to broader franchise mythology
- Discuss implications for future storylines
- Compare different media versions (comics vs movies vs TV)

🚫 ABSOLUTELY FORBIDDEN:
- "Insufficient data"
- "More information needed"
- Generic statements without specifics
- Single paragraph theories

✅ REQUIREMENTS:
- 3-4 FULL PARAGRAPHS minimum
- Named characters and actors
- Specific comic/episode references
- Easter egg explanations
- Franchise-wide connections"""

        prompt = f"""VISUAL DATA:
{json.dumps(request.vision_data, indent=2)}

{("🇺🇦 ВСІ ТЕОРІЇ УКРАЇНСЬКОЮ!" if is_ukrainian else "ALL THEORIES IN ENGLISH!")}

CREATE COMPLETE ANALYSIS:

1. **THEORY TITLE**: Short, punchy title mentioning source
2. **THEORY SUMMARY**: 3-4 FULL PARAGRAPHS
   - Paragraph 1: Source identification and context
   - Paragraph 2: Deep lore connections to comics/series
   - Paragraph 3: Character analysis and development
   - Paragraph 4: Future implications and multiverse connections
   
3. **EASTER EGGS**: List of hidden references with explanations
4. **EVIDENCE**: What you literally see in the frame
5. **PREDICTIONS**: 3-5 specific theories about future storylines
6. **CONNECTED STORYLINES**: Exact titles with years

🚫 FORBIDDEN:
- Single paragraph summaries
- Generic statements
- "Insufficient data"

Return JSON {("українською" if is_ukrainian else "in English")}:

STRUCTURE EXAMPLE:
{{
    "theory_title": "The No Way Home Integrated Suit Theory",
    "theory_summary": "PARAGRAPH 1: Context... PARAGRAPH 2: Lore connections... PARAGRAPH 3: Character analysis... PARAGRAPH 4: Future implications...",
    "easter_eggs": [
        {{"description": "Gold spider = Stark tech", "reference": "Iron Man #252", "significance": "Post-Endgame era indicator"}},
        {{"description": "Red-black color = Superior Spider-Man echo", "reference": "Superior Spider-Man #1", "significance": "Otto Octavius legacy"}}
    ],
    "evidence": ["Gold spider emblem", "Red-black suit", "NYC rooftop setting"],
    "predictions": [
        "Peter will face consequences of multiverse breach",
        "MJ memory loss arc similar to Brand New Day",
        "Introduction of Miles Morales in MCU Phase 6"
    ],
    "probability": 0.85,
    "connected_storylines": [
        "Spider-Man: No Way Home (2021)",
        "Amazing Spider-Man #546-548 (Brand New Day, 2008)",
        "Superior Spider-Man #1-31 (2013)"
    ],
    "fan_theory_type": "Multiverse Theory"
}}
"""

        # Initialize chat
        chat = LlmChat(
            api_key=api_key,
            session_id=f"lorehunter-theory-{os.urandom(8).hex()}",
            system_message=system_message
        ).with_model("gemini", "gemini-2.5-flash")
        
        user_message = UserMessage(text=prompt)
        
        print(f"🎯 Generating theory with Gemini...")
        response = await chat.send_message(user_message)
        print(f"✅ Theory response received (length: {len(response)} chars)")
        
        # Clean and parse
        cleaned = response.strip()
        if cleaned.startswith('```'):
            lines = cleaned.split('\n')
            cleaned = '\n'.join([l for l in lines if not l.startswith('```')]).strip()
        
        if not cleaned:
            print("❌ ERROR: Empty theory response from Gemini")
            raise Exception("Empty response from Gemini API")
        
        print(f"🔍 Parsing theory JSON...")
        theory_data = json.loads(cleaned)
        print(f"✅ Successfully parsed theory data")
        return {"success": True, "data": theory_data}
        
    except json.JSONDecodeError as e:
        print(f"❌ THEORY JSON PARSE ERROR: {str(e)}")
        print(f"❌ Raw response: {response[:500] if 'response' in locals() else 'No response'}")
        raise HTTPException(status_code=500, detail=f"JSON parse error: {str(e)}")
    except Exception as e:
        print(f"❌ THEORY GENERATION ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        print(f"❌ Full traceback:\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {str(e)}")
