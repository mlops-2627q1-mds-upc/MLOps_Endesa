"""Opt-in FR-11 comparison of selected-checkpoint HTTP and evaluation medians."""

from dataclasses import replace
import time

from fastapi.testclient import TestClient
import numpy as np
import pytest

from src.api.app import create_app
from src.api.openapi import example_request
from src.api.settings import Settings
from src.modeling.evaluate import EvaluationConfig, chronos_forecast
from src.modeling.predict import SELECTED_CHECKPOINT


@pytest.mark.model
def test_selected_checkpoint_http_matches_single_context_evaluator(
    request, model_checkpoint, monkeypatch
):
    """Use one sample stream per request and no held-out observations or tracking."""
    if not request.config.getoption("--run-api-parity"):
        pytest.skip("Pass --run-api-parity with the local selected checkpoint")

    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("TRANSFORMERS_OFFLINE", "1")
    settings = Settings(
        checkpoint=(model_checkpoint or SELECTED_CHECKPOINT).resolve(), cpu_threads=2
    )
    cfg = replace(EvaluationConfig.from_params(settings.params_path), batch_size=1, cpu_threads=2)
    payloads = [
        example_request().model_dump(),
        {"state": "NSW", "history": np.linspace(3000, 6500, 512).tolist()},
        example_request().model_dump(),
    ]

    # Startup verifies the selected weights and training lineage before either path runs.
    served = []
    with TestClient(create_app(settings)) as client:
        metadata = client.get("/metadata").raise_for_status().json()
        for payload in payloads:
            result = client.post("/forecast", json=payload).raise_for_status().json()
            assert result["checkpoint"] == metadata["checkpoint"]
            assert result["settings"]["seed"] == cfg.seed
            assert result["settings"]["num_samples"] == cfg.num_samples
            assert result["settings"]["cpu_threads"] == cfg.cpu_threads
            served.append(result["p50"])
    # A different request between two identical inputs must not advance their sample stream.
    np.testing.assert_array_equal(served[0], served[-1])

    expected, _ = chronos_forecast(
        np.asarray([payload["history"] for payload in payloads]),
        horizon=48,
        cfg=cfg,
        deadline=time.monotonic() + 180,
        checkpoint=settings.checkpoint,
        reset_seed_per_context=True,
    )
    np.testing.assert_array_equal(served, expected)
