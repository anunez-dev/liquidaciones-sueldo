from litestar import Controller, Response, post
from litestar.di import NamedDependency
from litestar.exceptions import ClientException
from litestar.params import JSONBody

from app.modules.empresas.repository import EmpresasRepository
from app.modules.empresas.schemas import Empresa
from app.modules.indicadores.service import IndicadoresService
from app.modules.liquidaciones.calculadora import calcular_liquidacion
from app.modules.liquidaciones.pdf import generar_pdf
from app.modules.liquidaciones.schemas import LiquidacionRequest
from app.modules.trabajadores.repository import TrabajadoresRepository
from app.modules.trabajadores.schemas import Trabajador


class LiquidacionesController(Controller):
    """Controller para generar liquidaciones de sueldo."""
    path = "/liquidaciones"

    @post("/pdf", status_code=200)
    async def crear_pdf(
        self,
        data: JSONBody[LiquidacionRequest],
        indicadores_service: NamedDependency[IndicadoresService],
        empresas_repository: NamedDependency[EmpresasRepository],
        trabajadores_repository: NamedDependency[TrabajadoresRepository],
    ) -> Response[bytes]:
        """Genera el PDF del período indicado y guarda los datos de la empresa y el trabajador."""
        indicadores = await indicadores_service.obtener(data.periodo)
        liquidacion = calcular_liquidacion(data, indicadores)
        if liquidacion.liquido < 0:
            raise ClientException("Los descuentos superan el total de haberes")
        pdf = generar_pdf(data, liquidacion, indicadores.previred)

        empresas_repository.guardar(Empresa(rut=data.empresa_rut, nombre=data.empresa_nombre))
        trabajadores_repository.guardar(
            Trabajador(
                empresa_rut=data.empresa_rut,
                rut=data.trabajador_rut,
                nombre=data.trabajador_nombre,
                cargo=data.cargo,
                fecha_ingreso=data.fecha_ingreso,
                contrato=data.contrato,
                afp=data.afp,
                salud=data.salud,
                plan_isapre_uf=data.plan_isapre_uf,
                sueldo_base=data.sueldo_base,
                jornada_semanal=data.jornada_semanal,
            )
        )

        return Response(
            pdf,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="liquidacion-{data.periodo}.pdf"'},
        )
