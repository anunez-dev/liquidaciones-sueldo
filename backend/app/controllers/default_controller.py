from litestar import Controller, get

class DefaultController(Controller):
    """Default controller para la aplicación."""

    @get("/")
    async def index(self) -> dict[str, str]:
        """Obtiene el mensaje de bienvenida para la ruta raíz."""
        return {"message": "Liquidaciones de sueldos"}