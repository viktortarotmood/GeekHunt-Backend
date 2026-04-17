from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from bson import ObjectId


class PyObjectId(str):
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.json_or_python_schema(
            json_schema=core_schema.str_schema(),
            python_schema=core_schema.union_schema([
                core_schema.is_instance_schema(ObjectId),
                core_schema.chain_schema([
                    core_schema.str_schema(),
                    core_schema.no_info_plain_validator_function(cls.validate),
                ])
            ]),
            serialization=core_schema.plain_serializer_function_ser_schema(
                lambda x: str(x)
            ),
        )

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)


class CharacterDetection(BaseModel):
    name: str
    costume: str
    confidence: float


class CostumeDetection(BaseModel):
    name: str
    description: str
    confidence: float


class SymbolDetection(BaseModel):
    symbol: str
    location: str
    confidence: float


class SettingDetection(BaseModel):
    location: str
    time_of_day: str
    atmosphere: str


class CGIAnomaly(BaseModel):
    type: str
    description: str
    confidence: float


class VisualReference(BaseModel):
    reference: str
    details: str


class VisionAnalysis(BaseModel):
    characters: List[CharacterDetection] = []
    costumes_and_suits: List[CostumeDetection] = []
    symbols_and_logos: List[SymbolDetection] = []
    settings: List[SettingDetection] = []
    text_on_screen: List[str] = []
    cgi_anomalies: List[CGIAnomaly] = []
    visual_references: List[VisualReference] = []
    overall_analysis: str


class ComicReference(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    comic_id: str
    title: str
    publisher: str
    year: int
    characters: List[str]
    keywords: List[str]
    iconic_scenes: List[str]
    synopsis: str

    class Config:
        json_encoders = {ObjectId: str}
        populate_by_name = True


class ComicMatch(BaseModel):
    comic: ComicReference
    score: int
    matched_keywords: List[str]
    confidence: float


class Theory(BaseModel):
    theory_title: str
    theory_summary: str
    evidence: List[str]
    predictions: List[str]
    probability: float
    connected_storylines: List[str]
    fan_theory_type: str


class ScanResult(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    scan_type: str  # "image" or "video"
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    vision_analysis: VisionAnalysis
    comic_matches: List[ComicMatch]
    theory: Optional[Theory] = None
    video_url: Optional[str] = None
    frame_count: Optional[int] = None

    class Config:
        json_encoders = {ObjectId: str, datetime: lambda v: v.isoformat()}
        populate_by_name = True


class ScanImageRequest(BaseModel):
    image_base64: str


class ScanURLRequest(BaseModel):
    url: str
    max_frames: int = 5


class ApiKeyUpdate(BaseModel):
    api_key: str
