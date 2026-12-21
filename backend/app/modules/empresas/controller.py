from litestar import Controller, get
from litestar.di import NamedDependency

from app.modules.empresas.repository import EmpresasRepository
from app.modules.empresas.schemas import Empresa


class EmpresasController(Controller):
    """Controller para consultar las empresas guardadas."""
    path = "/empresas"

    @get()
    async def listar(self, empresas_repository: NamedDependency[EmpresasRepository]) -> list[Empresa]:
        return empresas_repository.listar()
