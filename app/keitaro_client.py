import os
from typing import Any, Dict, List, Optional
import httpx
from dotenv import load_dotenv

load_dotenv()


class KeitaroClient:
    def __init__(self):
        self.base_url = os.getenv(
            "KEITARO_BASE_URL", "https://keitaro-for-tests.etolegko.com/admin_api/v1"
        ).rstrip("/")
        self.api_key = os.getenv("KEITARO_API_KEY", "")
        self.headers = {
            "Api-Key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def _request(
        self, method: str, endpoint: str, json_data: Optional[Dict[str, Any]] = None
    ) -> Any:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.request(
                method=method, url=url, headers=self.headers, json=json_data
            )
            if response.status_code >= 400:
                raise RuntimeError(
                    f"Keitaro API Error ({response.status_code}) on {endpoint}: {response.text}"
                )
            return response.json()

    async def get_offers(self) -> List[Dict[str, Any]]:
        return await self._request("GET", "/offers")

    async def get_domains(self) -> List[Dict[str, Any]]:
        return await self._request("GET", "/domains")

    async def get_groups(self) -> List[Dict[str, Any]]:
        return await self._request("GET", "/groups?type=campaigns")

    async def get_traffic_sources(self) -> List[Dict[str, Any]]:
        return await self._request("GET", "/traffic_sources")

    async def get_campaigns(self) -> List[Dict[str, Any]]:
        return await self._request("GET", "/campaigns")

    async def get_campaign_streams(self, campaign_id: int) -> List[Dict[str, Any]]:
        return await self._request("GET", f"/campaigns/{campaign_id}/streams")

    async def create_campaign(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("POST", "/campaigns", json_data=payload)

    async def create_stream(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("POST", "/streams", json_data=payload)

    async def update_stream(self, stream_id: int, payload: Dict[str, Any]) -> Dict[str, Any]:
        return await self._request("PUT", f"/streams/{stream_id}", json_data=payload)


keitaro_client = KeitaroClient()