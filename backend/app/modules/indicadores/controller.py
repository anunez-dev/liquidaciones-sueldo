from typing import Annotated

from litestar import Controller, get
from litestar.di import NamedDependency
from litestar.params import Parameter

from app.modules.indicadores.schemas.indicadores import Indicadores
from app.modules.indicadores.service import IndicadoresService


class IndicadoresController(Controller):
    """Controller para consultar los indicadores de un período."""
    path = "/indicadores"

    @get("/{periodo:str}")
    async def obtener(
        self,
        periodo: Annotated[str, Parameter(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")],
        indicadores_service: NamedDependency[IndicadoresService],
    ) -> Indicadores:
        """Obtiene los indicadores del período, en formato AAAA-MM."""
        return await indicadores_service.obtener(periodo)
