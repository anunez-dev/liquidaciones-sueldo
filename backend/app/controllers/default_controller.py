from litestar import Controller, get
from app.constants import URL_API_GAEL

class DefaultController(Controller):
    """Default controller para la aplicación."""

    @get("/")
    async def index(self) -> dict[str, str]:
        """Obtiene el mensaje de bienvenida para la ruta raíz."""
        return {"message": "Liquidaciones de sueldos"}