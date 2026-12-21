from decimal import ROUND_HALF_UP, Decimal

from app.modules.indicadores.schemas.indicadores import Indicadores
from app.modules.liquidaciones.schemas import Liquidacion, LiquidacionRequest

TASA_SALUD = Decimal("0.07")
TASA_GRATIFICACION = Decimal("0.25")
TOPE_GRATIFICACION_IMM = Decimal("4.75")
RECARGO_HORA_EXTRA = Decimal("1.5")


def pesos(valor: Decimal) -> int:
    return int(valor.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def coma(valor: Decimal) -> str:
    return str(valor).replace(".", ",")


def calcular_liquidacion(datos: LiquidacionRequest, indicadores: Indicadores) -> Liquidacion:
    previred = indicadores.previred

    # Haberes imponibles
    sueldo_base = Decimal(datos.sueldo_base)
    sueldo = pesos(sueldo_base * datos.dias_trabajados / 30)
    # Valor hora: remuneración de 28 días dividida por las horas de 4 semanas.
    valor_hora = sueldo_base * 28 / (30 * 4 * datos.jornada_semanal)
    horas_extra = pesos(valor_hora * RECARGO_HORA_EXTRA * datos.horas_extra)

    gratificacion = 0
    if datos.gratificacion_legal:
        # Art. 50 del Código del Trabajo: 25% con tope mensual de 4,75 IMM / 12.
        tope = TOPE_GRATIFICACION_IMM * previred.sueldo_minimo / 12
        base = sueldo + horas_extra + datos.otros_imponibles
        gratificacion = pesos(min(base * TASA_GRATIFICACION, tope))

    haberes_imponibles = [
        (f"Sueldo base ({datos.dias_trabajados} días)", sueldo),
        (f"Horas extra ({coma(datos.horas_extra)})", horas_extra),
        ("Gratificación legal", gratificacion),
        ("Otros haberes imponibles", datos.otros_imponibles),
    ]
    haberes_no_imponibles = [
        ("Colación", datos.colacion),
        ("Movilización", datos.movilizacion),
        ("Asignación familiar", datos.asignacion_familiar),
    ]
    total_imponible = sum(monto for _, monto in haberes_imponibles)
    total_haberes = total_imponible + sum(monto for _, monto in haberes_no_imponibles)

    # Descuentos legales
    tope_afp = previred.get_tope_imponible_afp()
    base_afp = min(Decimal(total_imponible), tope_afp)
    tasa_afp = previred.obtener_tasa_afp(datos.afp)
    afp = pesos(base_afp * tasa_afp / 100)

    salud = pesos(base_afp * TASA_SALUD)
    nombre_salud = "Fonasa (7%)"
    if datos.salud == "ISAPRE":
        salud = max(salud, pesos(datos.plan_isapre_uf * previred.get_uf()))
        nombre_salud = f"Isapre (plan {coma(datos.plan_isapre_uf)} UF, mínimo 7%)"
    # La salud rebaja la base del impuesto solo hasta el 7% del tope imponible.
    salud_deducible = min(salud, pesos(tope_afp * TASA_SALUD))

    tasa_afc = previred.afc_indefinido_trabajador if datos.contrato == "INDEFINIDO" else Decimal(0)
    base_afc = min(Decimal(total_imponible), previred.get_tope_imponible_cesantia())
    afc = pesos(base_afc * tasa_afc / 100)

    base_tributable = max(total_imponible - afp - salud_deducible - afc, 0)
    impuesto = indicadores.impunico.calcular_impuesto(base_tributable)

    descuentos_legales = [
        (f"AFP {datos.afp} ({coma(tasa_afp)}%)", afp),
        (nombre_salud, salud),
        (f"Seguro de cesantía ({coma(tasa_afc)}%)", afc),
        ("Impuesto único", impuesto),
    ]
    otros_descuentos = [("Anticipos y otros descuentos", datos.otros_descuentos)]
    total_descuentos = sum(monto for _, monto in descuentos_legales + otros_descuentos)

    return Liquidacion(
        haberes_imponibles=haberes_imponibles,
        haberes_no_imponibles=haberes_no_imponibles,
        descuentos_legales=descuentos_legales,
        otros_descuentos=otros_descuentos,
        total_imponible=total_imponible,
        base_tributable=base_tributable,
        total_haberes=total_haberes,
        total_descuentos=total_descuentos,
        liquido=total_haberes - total_descuentos,
    )
