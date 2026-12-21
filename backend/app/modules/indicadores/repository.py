import json
from datetime import date

from app.shared.database import Database


class IndicadoresRepository:
    """Guarda las respuestas originales de la API Gael por período (AAAA-MM)."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def crear_tabla(self) -> None:
        with self.db.conectar() as conexion:
            conexion.execute(
                """
                CREATE TABLE IF NOT EXISTS indicadores (
                    periodo TEXT PRIMARY KEY,
                    previred TEXT NOT NULL,
                    impunico TEXT NOT NULL,
                    consultado TEXT NOT NULL
                )
                """
            )

    def buscar(self, periodo: str) -> dict | None:
        with self.db.conectar() as conexion:
            fila = conexion.execute(
                "SELECT previred, impunico, consultado FROM indicadores WHERE periodo = ?", (periodo,)
            ).fetchone()
        if fila is None:
            return None
        return {
            "previred": json.loads(fila["previred"]),
            "impunico": json.loads(fila["impunico"]),
            "consultado": date.fromisoformat(fila["consultado"]),
        }

    def guardar(self, periodo: str, previred: dict, impunico: dict, consultado: date) -> None:
        with self.db.conectar() as conexion:
            conexion.execute(
                """
                INSERT OR REPLACE INTO indicadores (periodo, previred, impunico, consultado)
                VALUES (?, ?, ?, ?)
                """,
                (periodo, json.dumps(previred), json.dumps(impunico), consultado.isoformat()),
            )
