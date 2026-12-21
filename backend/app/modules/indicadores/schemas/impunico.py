from pydantic import BaseModel, ConfigDict, Field

from app.modules.indicadores.schemas.types import CLDecimal

class ImpunicoSchema(BaseModel):
    model_config = ConfigDict(extra='ignore')

    periodo: str = Field(alias="PeriodoNombre")

    # --- TRAMO 1 ---
    tr1_desde: CLDecimal = Field(alias="TR1Desde")
    tr1_hasta: CLDecimal = Field(alias="TR1Hasta")
    tr1_factor: CLDecimal = Field(alias="TR1Factor")
    tr1_rebaja: CLDecimal = Field(alias="TR1CReb")

    # --- TRAMO 2 ---
    tr2_desde: CLDecimal = Field(alias="TR2Desde")
    tr2_hasta: CLDecimal = Field(alias="TR2Hasta")
    tr2_factor: CLDecimal = Field(alias="TR2Factor")
    tr2_rebaja: CLDecimal = Field(alias="TR2CReb")

    # --- TRAMO 3 ---
    tr3_desde: CLDecimal = Field(alias="TR3Desde")
    tr3_hasta: CLDecimal = Field(alias="TR3Hasta")
    tr3_factor: CLDecimal = Field(alias="TR3Factor")
    tr3_rebaja: CLDecimal = Field(alias="TR3CReb")

    # --- TRAMO 4 ---
    tr4_desde: CLDecimal = Field(alias="TR4Desde")
    tr4_hasta: CLDecimal = Field(alias="TR4Hasta")
    tr4_factor: CLDecimal = Field(alias="TR4Factor")
    tr4_rebaja: CLDecimal = Field(alias="TR4CReb")

    # --- TRAMO 5 ---
    tr5_desde: CLDecimal = Field(alias="TR5Desde")
    tr5_hasta: CLDecimal = Field(alias="TR5Hasta")
    tr5_factor: CLDecimal = Field(alias="TR5Factor")
    tr5_rebaja: CLDecimal = Field(alias="TR5CReb")

    # --- TRAMO 6 ---
    tr6_desde: CLDecimal = Field(alias="TR6Desde")
    tr6_hasta: CLDecimal = Field(alias="TR6Hasta")
    tr6_factor: CLDecimal = Field(alias="TR6Factor")
    tr6_rebaja: CLDecimal = Field(alias="TR6CReb")

    # --- TRAMO 7 ---
    tr7_desde: CLDecimal = Field(alias="TR7Desde")
    tr7_hasta: CLDecimal = Field(alias="TR7Hasta")
    tr7_factor: CLDecimal = Field(alias="TR7Factor")
    tr7_rebaja: CLDecimal = Field(alias="TR7CReb")

    # --- TRAMO 8 ---
    tr8_desde: CLDecimal = Field(alias="TR8Desde")
    tr8_hasta: CLDecimal = Field(alias="TR8Hasta")
    tr8_factor: CLDecimal = Field(alias="TR8Factor")
    tr8_rebaja: CLDecimal = Field(alias="TR8CReb")

    def calcular_impuesto(self, base_tributable: float) -> int:
        """
        Busca en qué tramo cae la base tributable y calcula el impuesto.
        Retorna entero redondeado.
        """
        if base_tributable <= 0:
            return 0
            
        for i in range(1, 9):
            desde = getattr(self, f"tr{i}_desde")
            hasta = getattr(self, f"tr{i}_hasta")
            factor = getattr(self, f"tr{i}_factor")
            rebaja = getattr(self, f"tr{i}_rebaja")

            # Verificamos si la renta cae en este tramo
            if base_tributable <= hasta:
                impuesto = (base_tributable * factor) - rebaja
                return int(round(impuesto))
        
        # Si supera el tramo 8, aplica la logica del ultimo tramo
        return int(round((base_tributable * self.tr8_factor) - self.tr8_rebaja))