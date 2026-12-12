# Historical positional replay

The replay client sends validation histories to the [forecast HTTP API](api.md)
and records forecasts before releasing their observations. It runs outside the
endpoint. This is historical monitoring demonstration data, not live demand,
new final-test evaluation, or evidence of deployment on Virtech.

An origin `o` sends exactly the 512 source positions `[o-512, o)`. Step horizons
are **1 through 48**, with target position `o + horizon - 1`. The existing
[split protocol](../src/splits.py) supplies validation boundaries and stride.
Values remain in their source scale, including negative TAS values. The client
does not invent civil timestamps or assert MW units.

At replay clock `c`, model history may include positions strictly below `c`.
For monitoring, a target at `t` becomes available at **`t + 1 + delay`**.
The delay models label arrival to monitoring; it does not delay the historical
measurements available to the next forecast request. These are distinct channels.
For example, origin 512 uses positions 0..511; its first target, position 512,
is released at clock 518 with delay 5. Its last target, 559, releases at 565.

## Run a bounded validation range

Use the locked development environment (`uv sync --locked --dev`), including
the existing HTTPX dependency. Start the selected-model service as described in
the API guide after verifying its artifacts. Replay never loads a predictor or
falls back to a base model or a fixture. The integration test alone injects a
declared test predictor into the real API lifecycle.

Prepare an identity JSON file for the **expected** selected artifact and runtime
settings. Use the API response fields `model_id`, `model_revision`, `checkpoint`
(`sha256`, `training_run_id`) and `settings` (all executed settings documented in
the API guide). Review those against the intended release before replay; the
client will not adopt the identity of the first response automatically. Extra
response fields in this file are ignored. A checksum alone is insufficient:
training run, seed, sampling, CPU threads and the other executed settings must
also match.

Retrieve the DVC training and validation Parquets. The example uses **60 origins
per state** so one journal can supply both [forecast quality](forecast-quality.md)
and [demand drift](drift.md#replay-consumption-and-retry-behavior). Start with an
unused journal path. If you choose a different path, use it for replay, status
and both consumers.

```sh
uv run --locked --dev python -m src.monitoring run \
  --source-dir data/processed --params params.yaml \
  --identity temporary/selected-api-identity.json \
  --journal reports/replay/validation.sqlite \
  --endpoint http://127.0.0.1:8000 \
  --origin-start 195696 --origin-stop 198576 --origin-stride 48 \
  --states NSW VIC QLD SA TAS --observation-delay 4 \
  --max-forecasts 300 --max-seconds 600 --release-through 198580

uv run --locked --dev python -m src.monitoring status \
  --journal reports/replay/validation.sqlite
```

`--origin-stop` is exclusive. Each origin issues one request per state in the
listed order. The last target, 198575, releases at clock 198580 with delay 4.
Check for `"complete": true`, 300 completed forecasts, 14,400 matched steps and
zero pending steps. If the time budget runs out between requests, the command
prints the saved counts with `"complete": false`. Repeat the same command until
it completes. If a request times out, inspect `status` before retrying.
A completed run sends no more requests.

Each state/horizon pair needs 30 released samples for quality metrics. Drift
skips the first 192 positions (four origins) to align to a complete cycle, then
needs 2,688 positions (56 origins) per state. Starting at 195696 therefore
requires all 60 origins to fill the first drift window, `[195888, 198576)`.

The source loader opens only `train.parquet` and `validation.parquet`, verifies
their integer positions and ordered numeric columns, and hashes both files and
the exact parameter bytes. It never opens `test.parquet`.

`--max-forecasts` bounds successful requests per invocation (default 1, maximum
1000). `--max-seconds` defaults to 60 and cannot exceed 3600. The latter checks
between calls and response chunks; HTTPX separately bounds connect/read/write/
pool waits. It is not a hard process deadline. Response bodies are capped at
128 KiB. The normal per-forecast limit is `--max-attempts` durable HTTP attempts
(default 3, maximum 10), each with `--timeout-seconds` (default 10, maximum 60).
The retry delay defaults to 0.1 seconds and is bounded at 5 seconds. Transport
failures and HTTP 408/425/429/500/502/503/504 consume attempts and may retry;
other statuses, malformed responses, crossed quantiles and identity/settings
mismatches stop the invocation. There are no redirects or environment proxies
in the default client. An invocation that stops on a failed request exits
nonzero and preserves progress.

After the API recovers, rerun the original command with
`--resume-attempt-limit 6` to allow up to six total attempts for the first
pending forecast. The limit includes past attempts and must exceed the declared
`--max-attempts`, up to the same maximum of 10. Only recorded transport and
retryable HTTP failures are eligible for additional attempts. An unknown
interrupted attempt, invalid response or identity mismatch cannot extend the
budget. Subsequent forecasts use the original limit.

The CLI returns fixed reason codes in its failure JSON. For
`attempt_budget_exhausted`, inspect the saved counts before resuming.
For `journal_config_mismatch`, restore the original inputs and declarations.
`journal_unavailable` means the journal could not be opened or read. The JSON
keeps exception details out of the output.

Without `--release-through`, the clock stops at the last requested origin.
The next request advances it to its origin, releasing earlier labels there.
Use `--release-through` with `last_origin + 48 + delay` to release the last
targets when all forecasts have committed. The CLI defers this final position
while forecasts are pending. Other requests can advance from the saved clock
to the next unissued origin, or to the final position after the last forecast.
Use the same source range and delay on restart. Invocation limits and the
release-through position may change without creating a different run.

## Consume committed records

Consumers use public frozen dataclasses and `JournalReader` from `src.monitoring`.
They do not query SQLite tables. Every page is bounded to 1..10000 rows (default
1000). Hold one snapshot when counts and several pages must describe the same
committed state:

```python
from pathlib import Path
from src.monitoring import JournalReader

with JournalReader(Path("reports/replay/validation.sqlite")) as reader:
    with reader.snapshot():
        run = reader.run_info()
        counts = reader.counts()
        cursor = 0
        while rows := reader.matched_observations(after_id=cursor, limit=1000):
            for row in rows:
                print(row.state, row.origin, row.horizon,
                      row.p50, row.observed_value, row.seasonal_lag48)
            cursor = rows[-1].id
```

Close snapshots promptly; WAL allows the writer to commit while a reader retains
its snapshot. Outside an explicit snapshot, each method reads a fresh committed
state. Consumers should persist their own run ID and export cursor and refuse to
reuse that cursor for another run.

| Reader method | Record and meaning |
| --- | --- |
| `run_info()` | `RunInfo`: run ID, config/source SHA-256, canonical config/source manifest, `ModelIdentity`. |
| `counts()` | `ReplayCounts`: expected/completed forecasts, step/matched/pending counts, failed/unfinished attempts, clock, next origin and completion. |
| `forecast_steps(after_id=0, limit=1000)` | `ForecastStep`: stable step ID, forecast ID, state, origin, 1-based horizon, target position, p10/p50/p90, lag-48 baseline, model/source identity and input hash. Includes pending predictions without hidden labels. |
| `matched_observations(after_id=0, limit=1000)` | `MatchedObservation`: the same forecast fields plus forecast step ID, observed value and scheduled release position. Its `id` is a separate monotonic **match** ID. |
| `released_observations(after_id=0, limit=1000)` | `ReleasedObservation`: monotonic observation ID, state, position, value, scheduled release position, source reference and config hash. Unique per `(state, position)`, regardless of forecast overlap. |

The exported `seasonal_lag48` is computed with the existing
`evaluation.seasonal_forecast` from that request's identical history. Input hashes
cover the canonical `{state, history}` payload. Source references are canonical
JSON manifests containing the label, split, file hashes and numeric content hash.
`ModelIdentity` includes model ID/revision, checkpoint checksum, training run and
canonical `settings_json`. Release positions are positional integers, never wall
times. Deduplicated observations cover `[first_origin, last_origin + 48)` as the
clock permits. Separate match IDs prevent overlapping windows from causing late
joins to be skipped when consumers paginate incrementally.

`pending_steps = forecast_steps - matched_steps`. Failed HTTP requests and
unissued forecasts contribute no steps. Overlapping forecasts each receive their
own join for a target; drift instead uses the deduplicated observation reader.
`next_origin` becomes `None` when all requests finish, even if labels remain
pending. `complete` requires all expected forecasts and all their released joins.
`failed_attempts` counts recorded transport, HTTP, schema or identity failures.
`unfinished_attempts` counts calls started without a committed result: a request
may still be running, or an interruption may have left its remote outcome unknown.
Neither a running call nor an unknown outcome is reported as a confirmed failure.
Both consume the durable attempt budget until the run ends; an unknown outcome
stays visible even if a later attempt succeeds.

### Schema and identity contract

`src.monitoring.SCHEMA_VERSION` is **1**. The frozen record fields are defined in
[`src/monitoring/types.py`](../src/monitoring/types.py); the reader methods above
are the consumer interface for #82, #83 and #84. No record fields or stored data
were migrated when integrating the merged API from #86 and inference from #52.

The version-1 SQLite layout is:

| Table | Key and retained record |
| --- | --- |
| `run` | One singleton: run ID, canonical config/source manifests and hashes, clock and request cursor. |
| `attempts` | Integer ID; unique `(request_index, number)`; bounded outcome code. |
| `forecasts` | Forecast ID; unique `(state, origin)`; canonical request hash. |
| `steps` | Integer step ID; unique `(forecast_id, horizon)`; target, quantiles and lag-48 baseline. |
| `observations` | Integer observation ID; unique `(state, position)`; value and scheduled release position. |
| `matches` | Integer match ID; unique forecast step ID joined to a released observation ID. |

Readers and writers check the version, application marker and table/column
layout. A foreign database with `user_version=1` is also refused before changing
its journal mode. Table names describe the storage contract; consumers use the
public reader instead of SQL.

`input_sha256` hashes canonical JSON for `{state, history}` using sorted keys,
compact separators and finite numbers. `forecast_id` is SHA-256 of the UTF-8
string `run_id:state:origin:input_sha256`. It is deterministic within a run across
retries and restarts. A separate journal receives a separate random run ID even
when its source and configuration are identical. Step, match and observation IDs
are independent monotonic cursors scoped to that run. Model/settings and source
identities are carried by `RunInfo` and the exported records; do not combine
rows from different runs or retain a cursor without its run ID.

### Deterministic consumer fixture

The shared [fixture generator](../tests/replay_fixture.py) creates synthetic
train/validation files, parameters, a fictional model identity and a closed
journal. It sends requests only through an explicitly injected HTTPX
`MockTransport`; it loads no checkpoint and contacts no service. From the root:

```sh
uv run --locked --dev python -m tests.replay_fixture \
  --directory reports/replay/contract-v1
uv run --locked --dev python -m src.monitoring status \
  --journal reports/replay/contract-v1/replay.sqlite
```

The destination must not exist; the generator refuses to overwrite a directory.
Outputs stay under ignored `reports/replay/`. No final-test file is generated.
Tests can call `create_replay_fixture(tmp_path / "fixture")` and open the returned
`fixture.journal` with `JournalReader`; the returned source and config permit
explicit writer/restart scenarios in tests.

| Fixture declaration | Hand-calculated expectation |
| --- | --- |
| Source | Positions 0..607; `NSW[t]=t`, `TAS[t]=-t-1`; training ends at 512. |
| Requests | Origins 512 and 513, stride 1, states NSW then TAS: four forecasts and 192 steps. |
| Predictor | Exact linear continuation; p10/p90 are one unit below/above p50. Hashes `a` x 64 and training run `b` x 32 are fictional. |
| Monitoring delay | 2; position 512 releases at 515 and position 513 at 516. |
| Saved clock 516 | Six matched steps, four unique observations, 186 pending steps, zero failed/unfinished attempts. |
| Explicit final release at 563 | 192 matches, 98 unique observations, zero pending steps; restart sends no further HTTP. |

Overlapping origins intentionally produce more quality joins than unique drift
samples. Every matched p50 equals its observation, each interval has width 2,
and each lag-48 baseline has absolute error 48. These check consumer arithmetic
and release handling; they are fixture expectations without model-performance
meaning. Independent journals have different run/forecast IDs, while generated
values, requests and expected counts are deterministic. The
[contract tests](../tests/test_replay_contract.py) also check nested snapshots,
late join cursors and request identity retention across restart.

## Persistence, retries and retention

SQLite uses full synchronization, foreign keys and WAL. An empty database left by
interrupted first initialization is initialized on retry; foreign or unsupported
schemas are refused. An OS advisory lock
admits one writer per journal and is released automatically on process exit;
readers open the journal read-only. POSIX locking is tested locally; the Windows
locking branch requires platform verification. A forecast's 48 records, successful
attempt and request cursor commit in one transaction. Observations, joins and the
clock commit in another. The attempt is recorded **before** HTTP. A crash after a
remote success can repeat the HTTP call on restart, since the endpoint has no
idempotency key, but cannot duplicate local forecasts or joins. That interrupted
attempt still consumes the finite budget. Restarting preserves the attempt rows
and run identity. The optional resume limit authorizes more attempts for an
eligible stopped request without resetting prior attempts.

A journal binds the endpoint, state order, range, stride, delay, retry/timeout
policy, model/settings and exact source manifests. On restart, the CLI and
Python accept equivalent integer and float durations such as 10 and 10.0 seconds
for timeout or retry delay. The original run ID, manifest bytes and SHA-256
hashes stay unchanged. Different settings or invalid hashes prevent a restart.
The journal stores predictions, baselines, attempt reason codes and released
observations, not raw 512-value request histories, future labels or HTTP error
bodies. It has no automatic pruning or expiry: retain the entire journal as the
record of the declared bounded run. Archive it with SQLite's backup API or after
closing writers/readers so committed WAL contents are included. Keep journals and
sidecars under ignored `reports/replay/`; do not commit them or source datasets.

## Local evidence

```sh
uv run --locked --dev pytest tests/test_replay.py tests/test_replay_contract.py \
  tests/test_api.py tests/test_splits.py -q
make lint
make coverage
```

The replay tests use numbered positions to check input boundaries, every target
join, delayed and partial release, overlapping origins, retry exhaustion across
restarts, interrupted attempts, transactional rollback, schema/identity refusal,
source/config mismatch, snapshot consistency and a real local HTTP lifecycle with
a declared test predictor. They require no model weights or training. These are
source/interface checks. No frozen final-test data is evaluated.

On 28 October, a [bounded selected-model replay](../monitoring/replay/validation-smoke.json)
also passed on native macOS at commit `a021c3a`: the first 30 validation origins
`[195696, 197136)` across all five states produced 150 forecasts and 7,200 matched
steps, with delay 4 and zero final pending steps or failures. The first origin
was partially released before closing and reopening the writer; repeating the
completed invocation left counts unchanged. The API used one worker and two CPU
threads and was stopped afterward. The recorded 160.18 seconds covers startup
and the whole replay; it is not a request-latency benchmark or target-capacity
measurement. This subset does not establish full-validation interval calibration.
The retained summary remains evidence from that source and date; the integration
checks and synthetic fixture above do not constitute another real-model run.

To reproduce that range with the CLI above, use `--origin-stop 197136`, all five
states, `--max-forecasts 150 --max-seconds 300 --release-through 197140` and a new
journal. Keep delay 4 and the recorded artifact/settings. Container execution,
Windows lock checks and Virtech end-to-end verification remain pending.
