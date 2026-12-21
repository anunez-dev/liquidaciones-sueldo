import asyncio
from datetime import date

import httpx
from litestar.exceptions import ClientException, HTTPException

from app.modules.indicadores.api_gael.client import ApiGaelClient
from app.modules.indicadores.repository import IndicadoresRepository
from app.modules.indicadores.schemas.indicadores import Indicadores


def hoy() -> date:
    return date.today()


def mes(fecha: date) -> str:
    return fecha.strftime("%Y-%m")


class IndicadoresService:
    """Entrega los indicadores de un período, consultando la API Gael lo menos posible.

    Un mes consultado después de su cierre es definitivo. Si se consultó antes, sus valores
    pueden cambiar y se actualiza como máximo una vez al día.
    """

    def __init__(self, repositorio: IndicadoresRepository, cliente: ApiGaelClient) -> None:
        self.repositorio = repositorio
        self.cliente = cliente
        self._lock = asyncio.Lock()

    async def obtener(self, periodo: str) -> Indicadores:
        """Obtiene los indicadores del período, en formato AAAA-MM."""
        if periodo > mes(hoy()):
            raise ClientException(f"El período {periodo} aún no tiene indicadores")

        guardados = self._buscar_vigentes(periodo)
        if guardados is None:
            # El lock evita que solicitudes simultáneas consulten la API por el mismo período.
            async with self._lock:
                guardados = self._buscar_vigentes(periodo)
                if guardados is None:
                    return await self._descargar(periodo)
        return Indicadores.model_validate(guardados)

    def _buscar_vigentes(self, periodo: str) -> dict | None:
        guardados = self.repositorio.buscar(periodo)
        if guardados is None:
            return None
        consultado = guardados["consultado"]
        return guardados if mes(consultado) > periodo or consultado == hoy() else None

    async def _descargar(self, periodo: str) -> Indicadores:
        anio, numero_mes = periodo.split("-")
        try:
            previred = await self.cliente.get(f"previred/{numero_mes}{anio}")
            impunico = await self.cliente.get(f"impunico/{numero_mes}{anio}")
            indicadores = Indicadores.model_validate({"previred": previred, "impunico": impunico})
        except httpx.HTTPStatusError as e:
            # La API Gael responde con error cuando no tiene datos del período.
            raise HTTPException(
                status_code=502, detail=f"No hay indicadores disponibles para el período {periodo}"
            ) from e
        except httpx.HTTPError as e:
            raise HTTPException(status_code=502, detail="No fue posible conectar con la API Gael") from e
        except ValueError as e:
            raise HTTPException(status_code=502, detail="La API Gael entregó datos inválidos") from e

        self.repositorio.guardar(periodo, previred, impunico, hoy())
        return indicadores
