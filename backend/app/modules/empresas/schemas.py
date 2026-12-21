from pydantic import BaseModel

from app.shared.types import Rut, Texto


class Empresa(BaseModel):
    rut: Rut
    nombre: Texto
