import logging
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .bootstrap import ROOT, Container, Settings
from .knowledge.interfaces import router as knowledge
from .recognition.application import InvalidImage
from .recognition.interfaces import router as recognition
from .shared.interfaces import Services
from .statistics.interfaces import router as statistics

api = APIRouter()
for module in (recognition, statistics, knowledge):
    api.include_router(module)


@api.get("/health")
def health(services: Services):
    model = services.classifier.model
    db = services.settings.db
    loaded = getattr(model, "pipeline", None) is not None
    device = getattr(model, "device", "n/a")
    return {
        "status": "ok",
        "classifier_loaded": loaded,
        "device": device,
        "mps_active": loaded and device == "mps",
        "guide_count": len(services.knowledge.repository.all("en")),
        "stats_db_size": db.stat().st_size if db.exists() else 0,
    }


def create_app(settings=None, model=None):
    @asynccontextmanager
    async def lifespan(app):
        services = Container(settings or Settings(), model)
        app.state.services = services
        try:
            services.start()
            yield
        finally:
            services.engine.dispose()

    app = FastAPI(title="GreenEye", version="3.0", lifespan=lifespan)
    static = ROOT / "frontend" / "web"
    app.mount("/static", StaticFiles(directory=static), name="static")
    app.include_router(api, prefix="/api/v1")
    app.include_router(api, prefix="/api", include_in_schema=False)

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(static / "index.html")

    @app.get("/stats", include_in_schema=False)
    def stats():
        return FileResponse(static / "stats.html")

    @app.exception_handler(InvalidImage)
    async def invalid_image(request: Request, exc: InvalidImage):
        return JSONResponse({"detail": str(exc)}, status_code=400)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError):
        # Exclude request bodies, including Base64 data, from validation responses.
        errors = [
            {"loc": e["loc"], "msg": e["msg"], "type": e["type"]} for e in exc.errors()
        ]
        return JSONResponse({"detail": errors}, status_code=422)

    @app.exception_handler(Exception)
    async def unexpected(request: Request, exc: Exception):
        logging.getLogger(__name__).exception("Request failed.")
        return JSONResponse(
            {"detail": "Internal server error. Please try again."}, status_code=500
        )

    return app


app = create_app()
