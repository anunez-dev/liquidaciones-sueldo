import re
from typing import Annotated

from pydantic import AfterValidator, Field


def normalizar_rut(valor: str) -> str:
    """Lleva el RUT al formato 12.345.678-9, para identificarlo siempre igual."""
    limpio = re.sub(r"[.\-\s]", "", valor).upper()
    if not re.fullmatch(r"[0-9]{7,8}[0-9K]", limpio):
        raise ValueError("RUT inválido, use el formato 12.345.678-9")
    return f"{int(limpio[:-1]):,}-{limpio[-1]}".replace(",", ".")


Rut = Annotated[str, AfterValidator(normalizar_rut)]
Texto = Annotated[str, Field(min_length=1, max_length=100)]
