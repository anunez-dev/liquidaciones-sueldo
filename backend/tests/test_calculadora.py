import pytest

from app.modules.liquidaciones.calculadora import calcular_liquidacion
from app.modules.liquidaciones.schemas import LiquidacionRequest


def calcular(datos, indicadores, **cambios):
    return calcular_liquidacion(LiquidacionRequest(**datos | cambios), indicadores)


def descuentos(liquidacion):
    return [monto for _, monto in liquidacion.descuentos_legales]


def test_liquidacion_completa(datos, indicadores):
    resultado = calcular(
        datos, indicadores, horas_extra=10, colacion=50_000, movilizacion=40_000, otros_descuentos=30_000
    )
    # Gratificación con tope: 4,75 x 553.553 / 12
    assert [monto for _, monto in resultado.haberes_imponibles] == [1_200_000, 100_000, 219_115, 0]
    assert descuentos(resultado) == [171_204, 106_338, 9_115, 10_181]
    assert resultado.total_haberes == 1_609_115
    assert resultado.liquido == 1_282_277


def test_topes_imponibles_e_isapre(datos, indicadores):
    resultado = calcular(datos, indicadores, sueldo_base=7_000_000, salud="ISAPRE", plan_isapre_uf="8.5")
    # AFP sobre 90 UF, cesantía sobre 135,2 UF e Isapre por el valor del plan.
    assert descuentos(resultado)[:3] == [420_325, 352_239, 33_616]
    # La Isapre rebaja la base tributable solo hasta el 7% de 90 UF (261.071).
    assert resultado.base_tributable == 7_219_115 - 420_325 - 261_071 - 33_616


def test_isapre_cobra_al_menos_el_7_por_ciento(datos, indicadores):
    fonasa = calcular(datos, indicadores)
    isapre = calcular(datos, indicadores, salud="ISAPRE", plan_isapre_uf="0.5")
    assert descuentos(isapre) == descuentos(fonasa)


def test_plazo_fijo_proporcional_sin_cesantia(datos, indicadores):
    resultado = calcular(datos, indicadores, contrato="PLAZO_FIJO", dias_trabajados=15)
    assert resultado.haberes_imponibles[0][1] == 600_000
    assert descuentos(resultado)[2] == 0


@pytest.mark.parametrize(
    ("base", "impuesto"),
    [(0, 0), (977_940, 0), (1_500_000, 20_882), (5_000_000, 349_744), (30_000_000, 9_187_879)],
)
def test_tramos_de_impuesto(indicadores, base, impuesto):
    assert indicadores.impunico.calcular_impuesto(base) == impuesto


def test_afp_desconocida(indicadores):
    with pytest.raises(ValueError, match="AFP desconocida"):
        indicadores.previred.obtener_tasa_afp("OTRA")
