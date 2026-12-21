from pathlib import Path

from litestar import Litestar
from litestar.datastructures import CacheControlHeader
from litestar.di import Provide
from litestar.static_files import create_static_files_router

from app.config import RUTA_DB, RUTA_FRONTEND
from app.shared.database import Database
from app.modules.empresas.controller import EmpresasController
from app.modules.empresas.repository import EmpresasRepository
from app.modules.indicadores.api_gael.client import ApiGaelClient
from app.modules.indicadores.controller import IndicadoresController
from app.modules.indicadores.repository import IndicadoresRepository
from app.modules.indicadores.service import IndicadoresService
from app.modules.liquidaciones.controller import LiquidacionesController
from app.modules.trabajadores.controller import TrabajadoresController
from app.modules.trabajadores.repository import TrabajadoresRepository


def create_app(ruta_db: Path = RUTA_DB) -> Litestar:
    """Crea y configura la aplicación Litestar."""
    db = Database(ruta_db)
    indicadores = IndicadoresRepository(db)
    empresas = EmpresasRepository(db)
    trabajadores = TrabajadoresRepository(db)
    indicadores_service = IndicadoresService(indicadores, ApiGaelClient())

    return Litestar(
        route_handlers=[
            IndicadoresController,
            LiquidacionesController,
            EmpresasController,
            TrabajadoresController,
            create_static_files_router(
                path="/",
                directories=[RUTA_FRONTEND],
                html_mode=True,
                # El navegador revalida en cada visita para no mostrar estilos o scripts viejos.
                cache_control=CacheControlHeader(no_cache=True),
            ),
        ],
        dependencies={
            "indicadores_service": Provide(lambda: indicadores_service, sync_to_thread=False),
            "empresas_repository": Provide(lambda: empresas, sync_to_thread=False),
            "trabajadores_repository": Provide(lambda: trabajadores, sync_to_thread=False),
        },
        on_startup=[indicadores.crear_tabla, empresas.crear_tabla, trabajadores.crear_tabla],
    )


app = create_app()
