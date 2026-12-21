from litestar import Controller, get
from litestar.di import NamedDependency

from app.modules.trabajadores.repository import TrabajadoresRepository
from app.modules.trabajadores.schemas import Trabajador


class TrabajadoresController(Controller):
    """Controller para consultar los trabajadores guardados."""
    path = "/trabajadores"

    @get()
    async def listar(self, trabajadores_repository: NamedDependency[TrabajadoresRepository]) -> list[Trabajador]:
        return trabajadores_repository.listar()
