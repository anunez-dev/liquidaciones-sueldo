from pydantic import BaseModel

from app.modules.indicadores.schemas.impunico import ImpunicoSchema
from app.modules.indicadores.schemas.previred import PreviredSchema


class Indicadores(BaseModel):
    """Indicadores previsionales y tabla de impuesto único de un período."""

    previred: PreviredSchema
    impunico: ImpunicoSchema
