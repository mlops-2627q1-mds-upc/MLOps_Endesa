from collections import Counter
import hashlib
import io
from pathlib import Path
import zipfile

from loguru import logger
import numpy as np
import pandas as pd
import requests
import typer

from src.config import RAW_DATA_DIR

app = typer.Typer()

# Original source — Zenodo record pinned by DATASET_CARD.md SHA-256
ZENODO_URL = "https://zenodo.org/records/4659727/files/australian_electricity_demand_dataset.zip"
ZENODO_SHA256 = "b1439c28a631766bd05ee327f1f430a887b9f53b38a8cd5c0769ded1fd4aaf5a"

# Mapping from TSF series IDs to state codes.
# Order and IDs derived from the source archive; QUN renamed to QLD.
TSF_ID_TO_STATE = {
    "T1": "NSW",
    "T2": "VIC",
    "T3": "QLD",  # source uses "QUN"
    "T4": "SA",
    "T5": "TAS",
}


def _parse_tsf(content: bytes) -> tuple[list[str], list[np.ndarray]]:
    """Parse raw .tsf bytes and require each expected series ID exactly once."""
    col_names, col_types = [], []
    tsf_ids, series_list = [], []
    found_data = False

    for line in content.decode("cp1252").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        if line.startswith("@attribute"):
            parts = line.split()
            col_names.append(parts[1])
            col_types.append(parts[2])
        elif line.startswith("@data"):
            found_data = True
        elif found_data:
            parts = line.split(":")
            for i, (col, typ) in enumerate(zip(col_names, col_types)):
                if typ == "string" and col == "series_name":
                    tsf_ids.append(parts[i])
            values = np.array(
                [float(v) if v != "?" else np.nan for v in parts[-1].split(",")],
                dtype=np.float32,
            )
            series_list.append(values)

    counts = Counter(tsf_ids)
    missing = sorted(TSF_ID_TO_STATE.keys() - counts.keys())
    unknown = sorted(counts.keys() - TSF_ID_TO_STATE.keys())
    duplicate = sorted(tsf_id for tsf_id, count in counts.items() if count > 1)
    errors = []
    for label, ids in (("missing", missing), ("unknown", unknown), ("duplicate", duplicate)):
        if ids:
            errors.append(f"{label}: {', '.join(ids)}")
    if errors:
        raise ValueError(f"Invalid TSF series IDs ({'; '.join(errors)})")

    return tsf_ids, series_list


@app.command()
def main(
    output_dir: Path = RAW_DATA_DIR,
):
    logger.info(f"Downloading from Zenodo: {ZENODO_URL}")
    resp = requests.get(ZENODO_URL, timeout=120)
    resp.raise_for_status()

    actual_sha256 = hashlib.sha256(resp.content).hexdigest()
    if actual_sha256 != ZENODO_SHA256:
        raise ValueError(
            f"Archive SHA-256 mismatch: expected {ZENODO_SHA256}, got {actual_sha256}"
        )

    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        tsf_name = next(n for n in zf.namelist() if n.endswith(".tsf"))
        tsf_bytes = zf.read(tsf_name)

    tsf_ids, series_list = _parse_tsf(tsf_bytes)
    output_dir.mkdir(parents=True, exist_ok=True)
    # The empty marker is part of the six-file directory pinned in data/raw.dvc.
    marker = output_dir / ".gitkeep"
    if marker.is_symlink() or (
        marker.exists() and (not marker.is_file() or marker.stat().st_size)
    ):
        raise ValueError("Expected an empty .gitkeep in the raw data directory")
    if not marker.exists():
        marker.touch(exist_ok=False)

    for tsf_id, values in zip(tsf_ids, series_list, strict=True):
        state = TSF_ID_TO_STATE[tsf_id]
        # Positional index: timestamps from the source are unverified
        # for timezone and DST — use step index to avoid misleading callers.
        index = pd.RangeIndex(len(values), name="timestep")
        series = pd.Series(values, index=index, name=state)
        out_path = output_dir / f"{state}.parquet"
        series.to_frame().to_parquet(out_path)
        logger.info(f"Saved {tsf_id} -> {state}: {len(series):,} observations -> {out_path}")

    logger.success("Dataset download complete.")


if __name__ == "__main__":
    app()
