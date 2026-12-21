import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class Database:
    """Acceso a SQLite. Cada módulo es dueño de sus propias tablas."""

    def __init__(self, ruta: Path) -> None:
        self.ruta = ruta

    @contextmanager
    def conectar(self) -> Iterator[sqlite3.Connection]:
        """Abre una conexión, confirma los cambios si no hay errores y la cierra."""
        conexion = sqlite3.connect(self.ruta)
        conexion.row_factory = sqlite3.Row
        try:
            with conexion:
                yield conexion
        finally:
            conexion.close()
