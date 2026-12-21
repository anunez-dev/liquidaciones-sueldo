from app.shared.database import Database
from app.modules.trabajadores.schemas import Trabajador


class TrabajadoresRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def crear_tabla(self) -> None:
        with self.db.conectar() as conexion:
            conexion.execute(
                """
                CREATE TABLE IF NOT EXISTS trabajadores (
                    empresa_rut TEXT NOT NULL,
                    rut TEXT NOT NULL,
                    nombre TEXT NOT NULL,
                    cargo TEXT NOT NULL,
                    fecha_ingreso TEXT NOT NULL,
                    contrato TEXT NOT NULL,
                    afp TEXT NOT NULL,
                    salud TEXT NOT NULL,
                    plan_isapre_uf TEXT NOT NULL,
                    sueldo_base INTEGER NOT NULL,
                    jornada_semanal INTEGER NOT NULL,
                    PRIMARY KEY (empresa_rut, rut)
                )
                """
            )

    def listar(self) -> list[Trabajador]:
        with self.db.conectar() as conexion:
            filas = conexion.execute("SELECT * FROM trabajadores ORDER BY nombre").fetchall()
        return [Trabajador(**fila) for fila in filas]

    def guardar(self, trabajador: Trabajador) -> None:
        """Crea el trabajador o lo actualiza si ya existe en la empresa."""
        with self.db.conectar() as conexion:
            conexion.execute(
                """
                INSERT OR REPLACE INTO trabajadores (
                    empresa_rut, rut, nombre, cargo, fecha_ingreso, contrato,
                    afp, salud, plan_isapre_uf, sueldo_base, jornada_semanal
                ) VALUES (
                    :empresa_rut, :rut, :nombre, :cargo, :fecha_ingreso, :contrato,
                    :afp, :salud, :plan_isapre_uf, :sueldo_base, :jornada_semanal
                )
                """,
                trabajador.model_dump(mode="json"),
            )
