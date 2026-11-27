import json
import uuid
from typing import Any, Dict, List
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.keitaro_client import keitaro_client
from app.models import CampaignLog
from app.schemas import CampaignCreateRequest, CampaignOffersUpdateRequest

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Keitaro Wrapper API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")


def calculate_shares(offer_ids: List[int]) -> List[Dict[str, Any]]:
    count = len(offer_ids)
    base_share = 100 // count
    remainder = 100 % count

    result = []
    for idx, oid in enumerate(offer_ids):
        share = base_share + (1 if idx < remainder else 0)
        result.append({"offer_id": oid, "share": share, "state": "active"})
    return result


@app.get("/")
async def serve_frontend():
    return FileResponse("static/index.html")


@app.get("/api/metadata")
async def get_metadata():
    try:
        offers = await keitaro_client.get_offers()
        domains = await keitaro_client.get_domains()
        groups = await keitaro_client.get_groups()
        sources = await keitaro_client.get_traffic_sources()
        return {
            "offers": offers,
            "domains": domains,
            "groups": groups,
            "traffic_sources": sources,
        }
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.get("/api/campaigns")
async def list_campaigns(db: Session = Depends(get_db)):
    try:
        keitaro_campaigns = await keitaro_client.get_campaigns()
        logs = {log.keitaro_campaign_id: log for log in db.query(CampaignLog).all()}

        merged = []
        for camp in keitaro_campaigns:
            cid = camp.get("id")
            log = logs.get(cid)
            merged.append(
                {
                    **camp,
                    "local_geo": log.geo if log else None,
                    "tracked_locally": log is not None,
                }
            )
        return merged
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.post("/api/campaigns")
async def create_campaign_with_flows(
    req: CampaignCreateRequest, db: Session = Depends(get_db)
):
    try:
        domains = await keitaro_client.get_domains()
        groups = await keitaro_client.get_groups()
        sources = await keitaro_client.get_traffic_sources()

        domain_id = req.domain_id or (domains[0]["id"] if domains else None)
        group_id = req.group_id or (groups[0]["id"] if groups else None)
        source_id = req.traffic_source_id or (sources[0]["id"] if sources else None)

        alias = f"cmp_{uuid.uuid4().hex[:8]}"
        campaign_payload = {
            "name": req.name.strip(),
            "alias": alias,
            "type": "position",
            "domain_id": domain_id,
            "group_id": group_id,
            "traffic_source_id": source_id,
            "cost_type": "CPC",
            "cost_value": 0,
            "cost_currency": "USD",
            "state": "active",
        }
        created_campaign = await keitaro_client.create_campaign(campaign_payload)
        campaign_id = created_campaign["id"]

        geo_list = [g.strip().upper() for g in req.geo.split(",") if g.strip()]

        flow_1_payload = {
            "campaign_id": campaign_id,
            "name": "Flow 1 - Geo Redirect to Google",
            "type": "regular",
            "position": 1,
            "action_type": "http",
            "action_options": {"url": "https://google.com"},
            "filters": [{"name": "country", "mode": "accept", "payload": geo_list}],
            "state": "active",
        }
        stream_1 = await keitaro_client.create_stream(flow_1_payload)

        offers_payload = calculate_shares([req.offer_id])
        flow_2_payload = {
            "campaign_id": campaign_id,
            "name": "Flow 2 - Target Offers",
            "type": "regular",
            "position": 2,
            "schema": "landings",
            "action_type": "campaign",
            "offers": offers_payload,
            "filters": [],
            "state": "active",
        }
        stream_2 = await keitaro_client.create_stream(flow_2_payload)

        log = CampaignLog(
            keitaro_campaign_id=campaign_id,
            name=req.name.strip(),
            geo=",".join(geo_list),
            domain_id=domain_id,
            group_id=group_id,
            traffic_source_id=source_id,
            offers_snapshot=json.dumps(offers_payload),
        )
        db.add(log)
        db.commit()
        db.refresh(log)

        return {"campaign": created_campaign, "streams": [stream_1, stream_2]}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/campaigns/{campaign_id}/streams")
async def get_campaign_details(campaign_id: int):
    try:
        streams = await keitaro_client.get_campaign_streams(campaign_id)
        return {"campaign_id": campaign_id, "streams": streams}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.put("/api/campaigns/{campaign_id}/offers")
async def update_campaign_offers(
    campaign_id: int,
    req: CampaignOffersUpdateRequest,
    db: Session = Depends(get_db),
):
    try:
        streams = await keitaro_client.get_campaign_streams(campaign_id)
        if not streams:
            raise HTTPException(status_code=404, detail="კამპანიას ნაკადები ვერ მოეძებნა")

        offer_stream = next(
            (s for s in streams if s.get("offers") is not None and len(s.get("offers", [])) > 0),
            streams[-1],
        )

        unique_offer_ids = list(dict.fromkeys(req.offer_ids))
        updated_offers = calculate_shares(unique_offer_ids)

        update_payload = {**offer_stream, "offers": updated_offers}
        updated_stream = await keitaro_client.update_stream(offer_stream["id"], update_payload)

        log = (
            db.query(CampaignLog)
            .filter(CampaignLog.keitaro_campaign_id == campaign_id)
            .first()
        )
        if log:
            log.offers_snapshot = json.dumps(updated_offers)
            db.commit()

        return {"campaign_id": campaign_id, "stream": updated_stream, "offers": updated_offers}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))