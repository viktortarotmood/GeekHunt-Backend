import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "lorehunter_db")

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

# Collections
comic_refs_collection = db["comic_references"]
scans_collection = db["scans"]


async def init_db():
    """Initialize database with sample comic references"""
    # Check if already initialized
    count = await comic_refs_collection.count_documents({})
    if count > 0:
        print(f"Database already initialized with {count} comic references")
        return

    # Sample Marvel/DC comic database
    sample_comics = [
        {
            "comic_id": "comic_001",
            "title": "Amazing Fantasy #15",
            "publisher": "Marvel",
            "year": 1962,
            "characters": ["Spider-Man", "Peter Parker"],
            "keywords": ["red and blue suit", "spider symbol", "web shooter", "web pattern", "spider logo"],
            "iconic_scenes": ["upside down hanging", "web swinging", "first appearance"],
            "synopsis": "First appearance of Spider-Man. Peter Parker gains spider powers."
        },
        {
            "comic_id": "comic_002",
            "title": "Amazing Spider-Man #252",
            "publisher": "Marvel",
            "year": 1984,
            "characters": ["Spider-Man", "Peter Parker"],
            "keywords": ["black suit", "symbiote", "white spider logo", "darker tone"],
            "iconic_scenes": ["black costume debut", "symbiote bonding"],
            "synopsis": "Introduction of the black symbiote suit from Secret Wars."
        },
        {
            "comic_id": "comic_003",
            "title": "Spider-Man: No Way Home - Final Swing Suit",
            "publisher": "Marvel",
            "year": 2021,
            "characters": ["Spider-Man", "Peter Parker"],
            "keywords": ["homemade suit", "red and blue", "classic design", "fabric texture"],
            "iconic_scenes": ["final swing", "handmade costume"],
            "synopsis": "Peter's handmade suit after losing everything."
        },
        {
            "comic_id": "comic_004",
            "title": "Batman: The Dark Knight Returns",
            "publisher": "DC",
            "year": 1986,
            "characters": ["Batman", "Bruce Wayne"],
            "keywords": ["dark gray suit", "bat symbol", "utility belt", "armored", "older batman"],
            "iconic_scenes": ["lightning background", "rooftop stance"],
            "synopsis": "Older Batman returns to fight crime in dystopian Gotham."
        },
        {
            "comic_id": "comic_005",
            "title": "Spider-Man: Across the Spider-Verse",
            "publisher": "Marvel",
            "year": 2023,
            "characters": ["Miles Morales", "Gwen Stacy", "Spider-Man 2099"],
            "keywords": ["multiverse", "portal", "multiple spider-people", "dimensional travel"],
            "iconic_scenes": ["portal jumping", "spider-verse gathering"],
            "synopsis": "Miles travels across the multiverse meeting other Spider-People."
        },
        {
            "comic_id": "comic_006",
            "title": "Amazing Spider-Man #121 - Death of Gwen Stacy",
            "publisher": "Marvel",
            "year": 1973,
            "characters": ["Spider-Man", "Green Goblin", "Gwen Stacy"],
            "keywords": ["bridge", "falling", "green goblin", "tragic scene"],
            "iconic_scenes": ["bridge fall", "goblin's attack"],
            "synopsis": "The tragic death of Gwen Stacy at the hands of Green Goblin."
        },
        {
            "comic_id": "comic_007",
            "title": "Spider-Man 1994 Animated Series - Man-Spider",
            "publisher": "Marvel",
            "year": 1994,
            "characters": ["Spider-Man", "Man-Spider"],
            "keywords": ["mutation", "six arms", "monstrous", "cocoon", "transformation"],
            "iconic_scenes": ["spider mutation", "cocoon emergence"],
            "synopsis": "Peter mutates into the monstrous Man-Spider creature."
        },
        {
            "comic_id": "comic_008",
            "title": "Iron Man: Extremis",
            "publisher": "Marvel",
            "year": 2005,
            "characters": ["Iron Man", "Tony Stark"],
            "keywords": ["arc reactor", "nano tech", "red and gold", "repulsor", "chest piece"],
            "iconic_scenes": ["armor assembly", "arc reactor glow"],
            "synopsis": "Tony Stark integrates armor technology with his biology."
        },
        {
            "comic_id": "comic_009",
            "title": "Doctor Strange: Multiverse of Madness",
            "publisher": "Marvel",
            "year": 2022,
            "characters": ["Doctor Strange", "Scarlet Witch", "America Chavez"],
            "keywords": ["multiverse", "portals", "mystic symbols", "reality bending"],
            "iconic_scenes": ["multiverse travel", "reality warping"],
            "synopsis": "Doctor Strange explores dangerous multiversal threats."
        },
        {
            "comic_id": "comic_010",
            "title": "Venom: Lethal Protector",
            "publisher": "Marvel",
            "year": 1993,
            "characters": ["Venom", "Eddie Brock"],
            "keywords": ["black symbiote", "white spider logo", "teeth", "tongue", "anti-hero"],
            "iconic_scenes": ["venom transformation", "symbiote manifestation"],
            "synopsis": "Venom becomes an anti-hero protecting innocents."
        }
    ]

    result = await comic_refs_collection.insert_many(sample_comics)
    print(f"Initialized database with {len(result.inserted_ids)} comic references")
