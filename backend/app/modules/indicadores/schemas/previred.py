from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.modules.indicadores.schemas.types import CLDecimal

class PreviredSchema(BaseModel):
    model_config = ConfigDict(
        extra='ignore',
        populate_by_name=True
    )
    
    fecha_actualizacion: datetime = Field(alias="Fecha")
    periodo_palabra: str = Field(alias="UFDescPeriodo")

    # Indicadores Económicos (Usamos CLDecimal para conversión automática)
    uf_valor: CLDecimal = Field(alias="UFValPeriodo")
    uf_valor_anterior: CLDecimal = Field(alias="UFValPeriodoAnt")
    utm_valor: CLDecimal = Field(alias="UTMVal")
    uta_valor: CLDecimal = Field(alias="UTAVal")
    
    # Sueldos Mínimos
    sueldo_minimo: CLDecimal = Field(alias="RMITrabDepeInd")
    sueldo_minimo_menores: CLDecimal = Field(alias="RMIMen18May65")
    sueldo_minimo_casa_part: CLDecimal = Field(alias="RMITrabCasaPart")

    # Topes Imponibles (En UF)
    tope_afp_uf: CLDecimal = Field(alias="RTIAfpUF")
    tope_ips_uf: CLDecimal = Field(alias="RTIIpsUF")
    tope_cesantia_uf: CLDecimal = Field(alias="RTISegCesUF")
    
    # Seguro de Cesantía (Tasas)
    afc_indefinido_empleador: CLDecimal = Field(alias="AFCCpiEmpleador")
    afc_indefinido_trabajador: CLDecimal = Field(alias="AFCCpiTrabajador")
    afc_plazo_fijo_empleador: CLDecimal = Field(alias="AFCCpfEmpleador")
    
    # APV
    apv_tope_mensual_uf: CLDecimal = Field(alias="APVTopeMensUF")

    afam_a_monto: CLDecimal = Field(alias="AFamTramoAMonto")
    afam_a_tope: CLDecimal = Field(alias="AFamTramoAHasta")
    afam_b_monto: CLDecimal = Field(alias="AFamTramoBMonto")
    afam_b_tope: CLDecimal = Field(alias="AFamTramoBHasta")
    afam_c_monto: CLDecimal = Field(alias="AFamTramoCMonto")
    afam_c_tope: CLDecimal = Field(alias="AFamTramoCHasta")

    # --- DATOS DE AFPS ---
    # CAPITAL
    afp_capital_tasa: CLDecimal = Field(alias="AFPCapitalTasaDepTrab")
    afp_capital_sis: CLDecimal = Field(alias="AFPCapitalTasaInd") # Tasa Independiente suele incluir SIS
    
    # CUPRUM
    afp_cuprum_tasa: CLDecimal = Field(alias="AFPCuprumTasaDepTrab")
    
    # HABITAT
    afp_habitat_tasa: CLDecimal = Field(alias="AFPHabitatTasaDepTrab")
    
    # PLANVITAL
    afp_planvital_tasa: CLDecimal = Field(alias="AFPPlanVitalTasaDepTrab")
    
    # PROVIDA
    afp_provida_tasa: CLDecimal = Field(alias="AFPProVidaTasaDepTrab")
    
    # MODELO
    afp_modelo_tasa: CLDecimal = Field(alias="AFPModeloTasaDepTrab")
    
    # UNO
    afp_uno_tasa: CLDecimal = Field(alias="AFPUnoTasaDepTrab")

    # Tasa SIS General
    tasa_sis: CLDecimal = Field(alias="TasaSIS")

    # --- LÓGICA DE NEGOCIO INTEGRADA ---
    def obtener_tasa_afp(self, nombre_afp: str) -> float:
        """
        Retorna la tasa según el nombre de la AFP.
        Normaliza el nombre a mayúsculas para evitar errores.
        """
        nombre = nombre_afp.upper().strip()
        mapping = {
            "CAPITAL": self.afp_capital_tasa,
            "CUPRUM": self.afp_cuprum_tasa,
            "HABITAT": self.afp_habitat_tasa,
            "PLANVITAL": self.afp_planvital_tasa,
            "PROVIDA": self.afp_provida_tasa,
            "MODELO": self.afp_modelo_tasa,
            "UNO": self.afp_uno_tasa
        }
        if nombre not in mapping:
            raise ValueError(f"AFP desconocida: {nombre_afp!r}")
        return mapping[nombre]
    
    def get_uf(self) -> float:
        """Retorna el valor actual de la UF."""
        return self.uf_valor
    
    def get_utm(self) -> float:
        """Retorna el valor actual de la UTM."""
        return self.utm_valor
    
    def get_sueldo_minimo(self, es_menor: bool = False, es_casa_particular: bool = False) -> float:
        """Retorna el sueldo mínimo según el tipo de trabajador."""
        if es_casa_particular:
            return self.sueldo_minimo_casa_part
        elif es_menor:
            return self.sueldo_minimo_menores
        else:
            return self.sueldo_minimo
        
    def get_tope_imponible_afp(self) -> float:
        """Retorna el tope imponible para AFP en PESOS (UF * ValorUF)."""
        return self.tope_afp_uf * self.uf_valor
    
    def get_tope_imponible_ips(self) -> float:
        """Retorna el tope imponible para IPS en PESOS."""
        return self.tope_ips_uf * self.uf_valor
    
    def get_tope_imponible_cesantia(self) -> float:
        """Retorna el tope imponible para Seguro de Cesantía en PESOS."""
        return self.tope_cesantia_uf * self.uf_valor
    
    def get_tope_apv_mensual(self) -> float:
        """Retorna tope mensual APV en PESOS"""
        return self.apv_tope_mensual_uf * self.uf_valor