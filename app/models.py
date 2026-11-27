from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, Text
from app.database import Base


class CampaignLog(Base):
    __tablename__ = "campaign_logs"

    id = Column(Integer, primary_key=True, index=True)
    keitaro_campaign_id = Column(Integer, unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    geo = Column(String(50), nullable=False)
    domain_id = Column(Integer, nullable=True)
    group_id = Column(Integer, nullable=True)
    traffic_source_id = Column(Integer, nullable=True)
    offers_snapshot = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)