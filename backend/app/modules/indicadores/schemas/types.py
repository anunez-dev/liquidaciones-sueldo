from decimal import Decimal, InvalidOperation
from typing import Annotated

from pydantic import BeforeValidator


def parse_chilean_decimal(value: object) -> Decimal:
    """Convierte un valor numérico chileno (como "1.000,50") a Decimal."""
    if isinstance(value, str):
        cleaned = value.strip().replace(".", "").replace(",", ".")
        try:
            return Decimal(cleaned)
        except InvalidOperation as exc:
            raise ValueError(f"Valor numérico chileno inválido: {value!r}") from exc

    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Valor numérico inválido: {value!r}") from exc


CLDecimal = Annotated[Decimal, BeforeValidator(parse_chilean_decimal)]