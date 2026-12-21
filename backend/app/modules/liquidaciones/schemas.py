from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, model_validator

from app.modules.trabajadores.schemas import Afp, Contrato, Salud
from app.shared.types import Rut, Texto

Monto = Annotated[int, Field(ge=0)]


class LiquidacionRequest(BaseModel):
    """Datos del formulario para generar una liquidación."""

    periodo: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")

    empresa_nombre: Texto
    empresa_rut: Rut
    trabajador_nombre: Texto
    trabajador_rut: Rut
    cargo: Texto
    fecha_ingreso: date

    contrato: Contrato
    afp: Afp
    salud: Salud
    plan_isapre_uf: Decimal = Field(default=Decimal(0), ge=0)

    sueldo_base: int = Field(gt=0)
    dias_trabajados: int = Field(default=30, ge=1, le=30)
    jornada_semanal: int = Field(default=42, ge=1, le=45)
    horas_extra: Decimal = Field(default=Decimal(0), ge=0)
    gratificacion_legal: bool = True
    otros_imponibles: Monto = 0

    colacion: Monto = 0
    movilizacion: Monto = 0
    asignacion_familiar: Monto = 0

    otros_descuentos: Monto = 0

    @model_validator(mode="after")
    def validar_plan_isapre(self) -> "LiquidacionRequest":
        if self.salud == "ISAPRE" and self.plan_isapre_uf == 0:
            raise ValueError("Debe indicar el valor del plan Isapre en UF")
        return self


class Liquidacion(BaseModel):
    """Resultado del cálculo, con montos en pesos."""

    haberes_imponibles: list[tuple[str, int]]
    haberes_no_imponibles: list[tuple[str, int]]
    descuentos_legales: list[tuple[str, int]]
    otros_descuentos: list[tuple[str, int]]

    total_imponible: int
    base_tributable: int
    total_haberes: int
    total_descuentos: int
    liquido: int
