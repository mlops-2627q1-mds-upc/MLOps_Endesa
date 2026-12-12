"""FastAPI lifecycle and thin HTTP handlers for the selected forecaster."""

from collections.abc import Callable
from contextlib import asynccontextmanager
import logging
from typing import Annotated, Protocol

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from src.api import openapi
from src.api.metrics import MetricsMiddleware, ServiceMetrics
from src.api.schemas import (
    ForecastMetadata,
    ForecastRequest,
    ForecastResponse,
    HealthResponse,
    ReadyResponse,
)
from src.api.settings import Settings
from src.modeling.predict import ChronosForecaster, ForecastConfig

LOGGER = logging.getLogger(__name__)


class Predictor(Protocol):
    """Model operations used by HTTP serving and test fixtures."""

    def metadata(self) -> dict:
        """Return the loaded identity and settings without making a forecast."""

    def predict(self, history: list[float]) -> dict:
        """Return quantiles and the actual loaded artifact's identity."""


def load_predictor(settings: Settings) -> Predictor:
    """Load the selected artifact once, using only local model files."""
    config = ForecastConfig.from_params(
        settings.params_path, checkpoint=settings.checkpoint, cpu_threads=settings.cpu_threads
    )
    return ChronosForecaster(config, local_files_only=True)


def create_app(
    settings: Settings | None = None,
    predictor_factory: Callable[[Settings], Predictor] = load_predictor,
) -> FastAPI:
    """Create an app without loading weights until its lifespan starts."""
    settings = settings if settings is not None else Settings.from_env()

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        try:
            application.state.predictor = predictor_factory(settings)
            if application.state.predictor is None:
                raise RuntimeError("Predictor factory returned no model")
        except Exception as error:  # pylint: disable=broad-exception-caught
            LOGGER.error("Forecast model initialization failed (%s)", type(error).__name__)
            raise RuntimeError("Forecast model initialization failed") from error
        try:
            yield
        finally:
            application.state.predictor = None

    application = FastAPI(
        title="Endesa forecast API",
        description="Use GET /metadata to check the loaded model and accepted states. "
        "Try POST /forecast with the complete synthetic request. Positions follow the "
        "last observation at nominal 30-minute intervals, without calendar timestamps. "
        "Values retain their source scale. MW is unverified.",
        lifespan=lifespan,
    )
    application.state.predictor = None
    metrics = ServiceMetrics(lambda: application.state.predictor is not None)
    application.state.metrics = metrics
    application.add_middleware(MetricsMiddleware, metrics=metrics)

    @application.get("/metrics", include_in_schema=False)
    async def prometheus_metrics():
        """Expose this app's metrics; scrapes do not increment HTTP workload metrics."""
        return Response(generate_latest(metrics.registry), media_type=CONTENT_TYPE_LATEST)

    @application.exception_handler(RequestValidationError)
    async def invalid_request(_request: Request, error: RequestValidationError):
        # Do not echo request values, including NaN/Infinity or arbitrary extra fields.
        details = [{key: item[key] for key in ("loc", "msg", "type")} for item in error.errors()]
        return JSONResponse(status_code=422, content={"detail": details})

    def loaded_predictor() -> Predictor:
        predictor = application.state.predictor
        if predictor is None:
            raise HTTPException(status_code=503, detail="Model unavailable")
        return predictor

    @application.get("/health", response_model=HealthResponse, responses=openapi.HEALTH_RESPONSES)
    async def health():
        """Report process health without invoking or waiting for the model."""
        return {"status": "ok"}

    @application.get("/ready", response_model=ReadyResponse, responses=openapi.READY_RESPONSES)
    async def ready():
        """Report whether this lifecycle loaded a predictor successfully."""
        loaded_predictor()
        return {"status": "ready"}

    @application.get(
        "/metadata",
        response_model=ForecastMetadata,
        responses=openapi.METADATA_RESPONSES,
        summary="Discover supported inputs and the loaded model",
    )
    async def metadata():
        """Read the current contract and verified checkpoint identity without inference."""
        predictor = loaded_predictor()
        try:
            return ForecastMetadata.from_predictor(predictor.metadata())
        except (TypeError, ValueError) as error:
            LOGGER.error("Model metadata validation failed")
            raise HTTPException(status_code=500, detail="Invalid model metadata") from error

    @application.post(
        "/forecast",
        response_model=ForecastResponse,
        responses=openapi.FORECAST_RESPONSES,
        summary="Forecast the next 48 positions from 512 observations",
    )
    def forecast(
        payload: Annotated[ForecastRequest, Body(openapi_examples=openapi.REQUEST_EXAMPLES)],
    ):
        """Submit oldest first. p50 is the median and p10 to p90 is the central 80% interval."""
        predictor = loaded_predictor()
        with metrics.in_flight.track_inprogress():
            try:
                prediction = predictor.predict(payload.history)
            except Exception as error:  # pylint: disable=broad-exception-caught
                LOGGER.error("Forecast inference failed")
                raise HTTPException(status_code=503, detail="Forecast unavailable") from error
            try:
                return ForecastResponse.model_validate({**prediction, "state": payload.state})
            except (TypeError, ValueError) as error:
                LOGGER.error("Forecast output validation failed")
                raise HTTPException(status_code=500, detail="Invalid forecast output") from error

    return application
