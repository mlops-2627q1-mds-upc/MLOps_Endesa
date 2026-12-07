"""Verify that the exploratory comparison holds samples and alpha fixed."""

import numpy as np
import pandas as pd
import pytest

from src.drift.core import DriftConfig
from src.drift.seasonal import compare_seasonal_control


def test_annual_profile_centers_disjoint_reference_and_validation(monkeypatch):
    config = DriftConfig(train_end=416, validation_end=448, cycle_steps=2, max_windows=2)
    positions = np.arange(config.validation_end)
    demand = pd.DataFrame(
        {
            state: positions // 2 % 52 + positions % 2 + offset
            for offset, state in enumerate(config.states)
        }
    )
    calls = []

    def compare(reference, current, alpha):
        assert reference.shape == (104, 2)
        assert current.shape == (8, 2)
        assert alpha == pytest.approx(0.005)
        calls.append((reference.copy(), current.copy()))
        return {"status": "no_drift"}

    monkeypatch.setattr("src.drift.seasonal.ks_compare", compare)
    result = compare_seasonal_control(
        demand.iloc[:416], demand.iloc[416:], {"kind": "fixture"}, config
    )
    assert result["annual_profile_fit_bounds"] == [0, 208]
    assert result["annual_profile_years"] == 2
    assert result["state_windows"] == 10
    assert len(calls) == 20
    assert np.any(calls[0][0])
    for reference, observed in calls[1::2]:
        np.testing.assert_array_equal(reference, 0)
        np.testing.assert_array_equal(observed, 0)
