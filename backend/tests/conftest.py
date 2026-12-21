import json
from pathlib import Path

import pytest

from app.modules.indicadores.schemas.indicadores import Indicadores

# Respuestas reales de la API Gael para noviembre de 2026.
RESPUESTAS = {
    nombre: json.loads((Path(__file__).parent / f"{nombre}-112026.json").read_text())
    for nombre in ("previred", "impunico")
}


@pytest.fixture
def indicadores() -> Indicadores:
    return Indicadores.model_validate(RESPUESTAS)


@pytest.fixture
def datos() -> dict:
    return {
        "periodo": "2026-11",
        "empresa_nombre": "Empresa de Prueba SpA",
        "empresa_rut": "76.123.456-7",
        "trabajador_nombre": "Persona de Prueba",
        "trabajador_rut": "12.345.678-9",
        "cargo": "Analista",
        "fecha_ingreso": "2024-03-01",
        "contrato": "INDEFINIDO",
        "afp": "HABITAT",
        "salud": "FONASA",
        "sueldo_base": 1_200_000,
    }
