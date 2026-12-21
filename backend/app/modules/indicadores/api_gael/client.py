import httpx

from app.modules.indicadores.api_gael.config import URL_API_GAEL
from app.modules.indicadores.api_gael.config import API_GAEL_TIMEOUT

class ApiGaelClient:
    async def get(self, endpoint) -> dict:
        url = f"{URL_API_GAEL}/{endpoint}"
        async with httpx.AsyncClient(timeout=API_GAEL_TIMEOUT) as client:            
            response = await client.get(
                url, 
                headers={'Accept': 'application/json'}
            )
            response.raise_for_status()
            data = response.json()
        return data