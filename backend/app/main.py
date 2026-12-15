from litestar import Litestar

from app.controllers.api_gael_controller import ApiGaelController
from app.controllers.default_controller import DefaultController

app = Litestar(
    route_handlers=[
        DefaultController,
        ApiGaelController,
    ],
)
