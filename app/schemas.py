from typing import List, Optional
from pydantic import BaseModel, Field


class CampaignCreateRequest(BaseModel):
    name: str = Field(..., min_length=3)
    geo: str = Field(..., min_length=2)
    offer_id: int = Field(..., gt=0)
    domain_id: Optional[int] = None
    group_id: Optional[int] = None
    traffic_source_id: Optional[int] = None


class CampaignOffersUpdateRequest(BaseModel):
    offer_ids: List[int] = Field(..., min_length=1)