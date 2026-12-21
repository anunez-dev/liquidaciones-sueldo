import asyncio
from datetime import date

import httpx
import pytest
from litestar.testing import TestClient

from app.shared.database import Database
from app.main import create_app
from app.modules.indicadores import service
from app.modules.indicadores.api_gael.client import ApiGaelClient
from app.modules.indicadores.repository import IndicadoresRepository
from app.modules.indicadores.service import IndicadoresService
from tests.conftest import RESPUESTAS


@pytest.fixture
def llamadas(monkeypatch) -> list[str]:
    """Reemplaza la API Gael y registra cada llamada."""
    registro = []

    async def get(self, endpoint):
        registro.append(endpoint)
        await asyncio.sleep(0)
        nombre, periodo = endpoint.split("/")
        if periodo != "112026":
            respuesta = httpx.Response(500, request=httpx.Request("GET", "http://gael"))
            respuesta.raise_for_status()
        return RESPUESTAS[nombre]

    monkeypatch.setattr(ApiGaelClient, "get", get)
    return registro


@pytest.fixture
def cliente(tmp_path, llamadas):
    with TestClient(create_app(tmp_path / "test.db")) as cliente:
        yield cliente


def test_periodo_guardado_no_vuelve_a_consultar_la_api(cliente, llamadas, tmp_path):
    for _ in range(3):
        assert cliente.get("/indicadores/2026-11").status_code == 200
    assert llamadas == ["previred/112026", "impunico/112026"]

    # Tampoco después de reiniciar la aplicación.
    with TestClient(create_app(tmp_path / "test.db")) as reiniciada:
        assert reiniciada.get("/indicadores/2026-11").status_code == 200
    assert len(llamadas) == 2


def test_mes_en_curso_se_actualiza_una_vez_al_dia_hasta_el_cierre(cliente, llamadas, monkeypatch):
    # Cada fecha con el total de consultas esperado (dos llamadas por consulta).
    pasos = [
        (date(2026, 11, 10), 1),
        (date(2026, 11, 10), 1),
        (date(2026, 11, 11), 2),
        (date(2026, 11, 30), 3),
        (date(2026, 12, 5), 4),  # Primera consulta tras el cierre: valores definitivos.
        (date(2026, 12, 6), 4),
        (date(2027, 3, 1), 4),
    ]
    for fecha, consultas in pasos:
        monkeypatch.setattr(service, "hoy", lambda fecha=fecha: fecha)
        assert cliente.get("/indicadores/2026-11").status_code == 200
        assert len(llamadas) == consultas * 2, fecha


def test_solicitudes_simultaneas_consultan_una_vez(llamadas, tmp_path):
    repositorio = IndicadoresRepository(Database(tmp_path / "test.db"))
    repositorio.crear_tabla()
    servicio = IndicadoresService(repositorio, ApiGaelClient())

    async def simultaneas():
        await asyncio.gather(*(servicio.obtener("2026-11") for _ in range(5)))

    asyncio.run(simultaneas())
    assert len(llamadas) == 2


def test_errores_de_periodo(cliente, llamadas):
    assert cliente.get("/indicadores/2999-01").status_code == 400
    assert cliente.get("/indicadores/112026").status_code == 400
    assert llamadas == []
    assert cliente.get("/indicadores/1990-01").status_code == 502


def test_pdf_guarda_empresa_y_trabajador_sin_duplicar(cliente, datos):
    respuesta = cliente.post("/liquidaciones/pdf", json=datos)
    assert respuesta.status_code == 200
    assert respuesta.content.startswith(b"%PDF")

    # El mismo RUT escrito sin puntos actualiza el registro existente.
    cambios = {"trabajador_rut": "123456789", "sueldo_base": 1_300_000}
    assert cliente.post("/liquidaciones/pdf", json=datos | cambios).status_code == 200

    assert cliente.get("/empresas").json() == [{"rut": "76.123.456-7", "nombre": "Empresa de Prueba SpA"}]
    trabajadores = cliente.get("/trabajadores").json()
    assert [(t["rut"], t["sueldo_base"]) for t in trabajadores] == [("12.345.678-9", 1_300_000)]


def test_descuentos_excesivos_no_guardan(cliente, datos):
    respuesta = cliente.post("/liquidaciones/pdf", json=datos | {"otros_descuentos": 9_000_000})
    assert respuesta.status_code == 400
    assert cliente.get("/trabajadores").json() == []


def test_inicio_sirve_el_generador(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert '<form id="liquidacion">' in respuesta.text
    assert cliente.get("/app.js").status_code == 200


def test_calcular_devuelve_el_detalle_sin_guardar(cliente, datos):
    respuesta = cliente.post("/liquidaciones/calcular", json=datos)
    assert respuesta.status_code == 200
    liquidacion = respuesta.json()
    assert liquidacion["liquido"] == liquidacion["total_haberes"] - liquidacion["total_descuentos"]
    assert cliente.get("/trabajadores").json() == []
