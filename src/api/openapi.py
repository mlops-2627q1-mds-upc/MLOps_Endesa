"""Runnable request and illustrative responses for Swagger UI and API clients."""

import math

from src.api.schemas import ForecastMetadata, ForecastRequest, ForecastResponse, InvalidRequest


def example_request() -> ForecastRequest:
    """Build the complete synthetic TAS history, including negative values."""
    history = [15 + 20 * math.sin(2 * math.pi * i / 48) for i in range(512)]
    return ForecastRequest(state="TAS", history=history)


def _illustration() -> ForecastMetadata:
    """Use recognizable placeholders for examples, never for a live response."""
    return ForecastMetadata.from_predictor(
        {
            "model_id": "chronos-t5-small-fine-tuned",
            "model_revision": "local-sha256:" + "0" * 64,
            "checkpoint": {"sha256": "0" * 64, "training_run_id": "0" * 32},
            "value_scale": "source",
            "context_length": 512,
            "horizon": 48,
            "settings": {
                "num_samples": 20,
                "seed": 7,
                "device": "cpu",
                "cpu_threads": 2,
                "dtype": "float32",
                "sampling": {"temperature": 1.0, "top_k": 50, "top_p": 1.0},
                "quantile_method": "linear",
                "point_statistic": "median",
            },
        }
    )


def _example(description: str, value: dict) -> dict:
    return {"description": description, "content": {"application/json": {"example": value}}}


def _error(description: str, *details: str) -> dict:
    """Describe the exact public HTTPException messages for this operation."""
    response = _example(description, {"detail": details[0]})
    response["content"]["application/json"]["schema"] = {
        "type": "object",
        "required": ["detail"],
        "properties": {"detail": {"type": "string", "enum": list(details)}},
    }
    return response


REQUEST_EXAMPLES = {
    "tas": {
        "summary": "Synthetic TAS history with all 512 observations",
        "value": example_request().model_dump(),
    }
}
HEALTH_RESPONSES = {200: _example("Process is alive.", {"status": "ok"})}
UNAVAILABLE = _error("No predictor is loaded.", "Model unavailable")
READY_RESPONSES = {200: _example("Predictor is loaded.", {"status": "ready"}), 503: UNAVAILABLE}
METADATA_RESPONSES = {
    200: _example(
        "Active contract. The example uses placeholder identifiers.",
        _illustration().model_dump(),
    ),
    500: _error("The predictor reported invalid metadata.", "Invalid model metadata"),
    503: UNAVAILABLE,
}
FORECAST_RESPONSES = {
    200: _example(
        "Ordered quantiles. The example uses synthetic values and placeholder identifiers.",
        ForecastResponse(
            **_illustration().model_dump(exclude={"supported_states"}),
            state="TAS",
            p10=[-2.0] * 48,
            p50=[0.0] * 48,
            p90=[2.0] * 48,
        ).model_dump(),
    ),
    400: _error("Could not decode the request body.", "There was an error parsing the body"),
    422: {
        "model": InvalidRequest,
        **_example(
            "Malformed JSON or invalid fields. Check the state, history length and numeric "
            "values. loc identifies the field and zero-based index when applicable.",
            {
                "detail": [
                    {
                        "loc": ["body", "history", 0],
                        "msg": "Input should be a valid number",
                        "type": "float_type",
                    }
                ]
            },
        ),
    },
    500: _error("Invalid prediction, settings or identity.", "Invalid forecast output"),
    503: _error("No predictor or inference failed.", "Model unavailable", "Forecast unavailable"),
}


if __name__ == "__main__":
    print(example_request().model_dump_json())
