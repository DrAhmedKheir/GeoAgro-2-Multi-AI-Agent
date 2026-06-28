from typing import Literal, Optional, Any
from pydantic import BaseModel, Field


Country = Literal["Egypt", "Morocco", "India", "GCC", "Other"]
ProductionSystem = Literal["irrigated", "rainfed", "dryland", "desert", "greenhouse", "mixed"]
Language = Literal["Arabic", "English", "French", "Hindi", "Darija"]


class FarmerRequest(BaseModel):
    country: Country
    system: ProductionSystem
    language: Language
    crop: str = Field(..., example="wheat")
    question: str = Field(..., example="When should I irrigate my wheat field?")
    lat: float
    lon: float
    field_id: Optional[str] = None
    crop_stage: Optional[str] = None
    sowing_date: Optional[str] = None
    image_path: Optional[str] = None
    farmer_notes: Optional[str] = None


class AgentResult(BaseModel):
    agent_name: str
    status: str
    data: dict[str, Any]
    confidence: float = Field(ge=0, le=1)
    notes: str = ""


class AdvisoryResponse(BaseModel):
    country: Country
    system: ProductionSystem
    crop: str
    advisory_type: str
    recommendation: str
    recommendation_local_language: str
    scientific_basis: dict[str, Any]
    confidence: float
    requires_expert_review: bool
    expert_review_reason: list[str]
    next_actions: list[str]
    generated_at: str
