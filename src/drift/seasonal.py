"""Exploratory paired check of annual seasonality in the historical control."""

import time

import numpy as np

from src.drift.core import build_reference, cycle_features, deadline_after, ks_compare
from src.drift.data import config_record

WEEKS_PER_YEAR = 52


def _annual_profile(train, reference, reference_start):
    """Fit the adjustment on complete training years before the KS reference."""
    config = reference.config
    year_steps = WEEKS_PER_YEAR * config.cycle_steps
    years = reference_start // year_steps
    if years < 2:
        raise ValueError("Seasonal comparison needs at least two earlier training years")
    start = reference_start - years * year_steps
    training = train.reindex(index=range(start, reference_start), columns=config.states)
    if not np.isfinite(training.to_numpy(dtype=float)).all():
        raise ValueError("Annual profile requires complete training cycles")
    profile = np.stack(
        [
            cycle_features(training[state].to_numpy(dtype=float), reference.template[index])
            .reshape(years, WEEKS_PER_YEAR, 2)
            .mean(axis=0)
            for index, state in enumerate(config.states)
        ]
    )
    return profile, [start, reference_start], years


def compare_seasonal_control(train, validation, source: dict, config, max_seconds=120) -> dict:
    """Hold KS samples, windows and thresholds fixed while centering annual phase."""
    deadline = deadline_after(max_seconds)
    reference = build_reference(train, config, source)
    reference_start = config.reference_end - config.reference_cycles * config.cycle_steps
    profile, fit_bounds, years = _annual_profile(train, reference, reference_start)
    reference_phase = np.arange(config.reference_cycles) % WEEKS_PER_YEAR
    adjusted_reference = reference.features - profile[:, reference_phase, :]
    alpha = config.family_alpha / (len(config.states) * config.max_windows)

    windows = []
    for window in range(config.max_windows):
        start, stop = config.bounds(window)
        observed = validation.reindex(index=range(start, stop), columns=config.states)
        relative_cycle = (start - reference_start) // config.cycle_steps
        phase = (relative_cycle + np.arange(config.window_cycles)) % WEEKS_PER_YEAR
        baseline_alerts, adjusted_alerts = [], []
        for index, state in enumerate(config.states):
            if time.monotonic() > deadline:
                raise TimeoutError("Seasonal comparison exceeded max_seconds")
            current = cycle_features(
                observed[state].to_numpy(dtype=float), reference.template[index]
            )
            baseline = ks_compare(reference.features[index], current, alpha)
            adjusted = ks_compare(
                adjusted_reference[index], current - profile[index, phase], alpha
            )
            if baseline["status"] == "drift":
                baseline_alerts.append(state)
            if adjusted["status"] == "drift":
                adjusted_alerts.append(state)
        windows.append(
            {
                "window": window + 1,
                "bounds": [start, stop],
                "baseline_alerts": baseline_alerts,
                "seasonal_adjusted_alerts": adjusted_alerts,
            }
        )

    return {
        "schema_version": 1,
        "evidence_kind": "exploratory_annual_phase_control",
        "source": source,
        "reference_sha256": reference.sha256,
        "configuration": config_record(config),
        "annual_profile_fit_bounds": fit_bounds,
        "annual_profile_years": years,
        "weeks_per_year": WEEKS_PER_YEAR,
        "state_windows": len(config.states) * len(windows),
        "baseline_alarms": sum(len(window["baseline_alerts"]) for window in windows),
        "seasonal_adjusted_alarms": sum(
            len(window["seasonal_adjusted_alerts"]) for window in windows
        ),
        "windows": windows,
    }
