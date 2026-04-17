from typing import List, Dict, Any
from models import ComicMatch, ComicReference
from database import comic_refs_collection


class ComicService:
    async def match_comics(self, vision_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Match detected visual elements to comic database
        Returns list of comic matches with scores
        """
        try:
            # Extract keywords from vision data
            keywords = []
            
            # From characters
            for char in vision_data.get('characters', []):
                keywords.append(char.get('name', '').lower())
                keywords.append(char.get('costume', '').lower())
            
            # From costumes
            for costume in vision_data.get('costumes_and_suits', []):
                keywords.append(costume.get('name', '').lower())
                keywords.extend(costume.get('description', '').lower().split())
            
            # From symbols
            for symbol in vision_data.get('symbols_and_logos', []):
                keywords.append(symbol.get('symbol', '').lower())
            
            # From visual references
            for ref in vision_data.get('visual_references', []):
                keywords.append(ref.get('reference', '').lower())
            
            # Filter short words
            keywords = [k for k in keywords if k and len(k) > 2]
            
            # Get all comics from database
            comics = await comic_refs_collection.find().to_list(length=100)
            
            matches = []
            for comic in comics:
                score = 0
                matched_keywords = []
                
                # Check character matches
                for char in vision_data.get('characters', []):
                    char_name = char.get('name', '').lower()
                    if any(char_name in c.lower() for c in comic['characters']):
                        score += 10
                        matched_keywords.append(char_name)
                
                # Check keyword matches
                for keyword in keywords:
                    if any(keyword in k.lower() for k in comic['keywords']):
                        score += 3
                        matched_keywords.append(keyword)
                    
                    # Check in synopsis
                    if keyword in comic['synopsis'].lower():
                        score += 1
                        matched_keywords.append(keyword)
                
                if score > 0:
                    comic_ref = ComicReference(**comic)
                    matches.append({
                        "comic": comic_ref.dict(by_alias=True),
                        "score": score,
                        "matched_keywords": list(set(matched_keywords)),
                        "confidence": min(score / 20.0, 1.0)
                    })
            
            # Sort by score
            matches.sort(key=lambda x: x['score'], reverse=True)
            
            return matches[:5]  # Return top 5
            
        except Exception as e:
            print(f"Comic matching error: {e}")
            return []
