from app.shared.database import Database
from app.modules.empresas.schemas import Empresa


class EmpresasRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def crear_tabla(self) -> None:
        with self.db.conectar() as conexion:
            conexion.execute(
                "CREATE TABLE IF NOT EXISTS empresas (rut TEXT PRIMARY KEY, nombre TEXT NOT NULL)"
            )

    def listar(self) -> list[Empresa]:
        with self.db.conectar() as conexion:
            filas = conexion.execute("SELECT * FROM empresas ORDER BY nombre").fetchall()
        return [Empresa(**fila) for fila in filas]

    def guardar(self, empresa: Empresa) -> None:
        """Crea la empresa o la actualiza si el RUT ya existe."""
        with self.db.conectar() as conexion:
            conexion.execute(
                "INSERT OR REPLACE INTO empresas (rut, nombre) VALUES (:rut, :nombre)",
                empresa.model_dump(),
            )
