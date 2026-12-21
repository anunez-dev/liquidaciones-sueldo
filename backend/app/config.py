from pathlib import Path

RUTA_BACKEND = Path(__file__).resolve().parent.parent
RUTA_DB = RUTA_BACKEND / "liquidaciones.db"
RUTA_FRONTEND = RUTA_BACKEND.parent / "frontend"
