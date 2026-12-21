from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from app.shared.types import Rut, Texto

Contrato = Literal["INDEFINIDO", "PLAZO_FIJO"]
Afp = Literal["CAPITAL", "CUPRUM", "HABITAT", "MODELO", "PLANVITAL", "PROVIDA", "UNO"]
Salud = Literal["FONASA", "ISAPRE"]


class Trabajador(BaseModel):
    """Trabajador de una empresa, con las condiciones vigentes de su contrato."""

    empresa_rut: Rut
    rut: Rut
    nombre: Texto
    cargo: Texto
    fecha_ingreso: date
    contrato: Contrato
    afp: Afp
    salud: Salud
    plan_isapre_uf: Decimal
    sueldo_base: int
    jornada_semanal: int
