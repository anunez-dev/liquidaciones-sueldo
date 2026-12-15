import httpx
from litestar import Controller, get

from app.constants import URL_API_GAEL
from app.models.previred_model import PreviredModel
from app.models.impunico_model import ImpunicoModel


class ApiGaelController(Controller):
    """Controller para obtener datos de la API Gael."""
    path = "/api-gael"

    @get("/previred/{fecha_url:str}")
    async def api_gael(self, fecha_url: str) -> dict[str, str]:
        """Obtiene datos de la API Gael para una fecha específica."""

        url = f"{URL_API_GAEL}/previred/{fecha_url}"

        async with httpx.AsyncClient(timeout=5) as client:            
            response = await client.get(
                url, 
                headers={'Accept': 'application/json'}
            )
            response.raise_for_status()
            data_previred = response.json()

        url = f"{URL_API_GAEL}/impunico/{fecha_url}"
        async with httpx.AsyncClient(timeout=5) as client:            
            response = await client.get(
                url, 
                headers={'Accept': 'application/json'}
            )
            response.raise_for_status()
            data_impunico = response.json()

        return {
            "message": "API Gael endpoint", 
            "data": PreviredModel(**data_previred).model_dump(), 
            "data_impunico": ImpunicoModel(**data_impunico).model_dump()
        }