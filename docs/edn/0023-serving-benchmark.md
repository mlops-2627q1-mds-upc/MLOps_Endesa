# EDN-023: How long does it take to get the first forecast?

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M4
- **Activity / Topic:** Measuring response times on Virtech (#76)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I decided to measure startup separately from the time it took to get a
forecast once the API was ready. We ran the test twice on Virtech, each time with
a fresh copy of the API and the same input and settings.

## Rationale

Sending requests to the API while it was already running would have left out
the time it took to load the model. Testing a copy meant we could measure that
time without interrupting the service.

## AI Involvement

I discussed how to time the requests with Codex. It wrote and tested the
program and found two problems with how it handled the end of each run.
*(Information seeking, alternative generation, alternative assessment,
recommendation, solution generation and other)*

## Response to AI

The program could finish writing the results and still fail afterwards. Before
using the timings, I wanted to check that they belonged to a run that had
finished successfully and that its copy of the API had stopped. *(Used as
input for further analysis)*

## Assessment of the AI Contribution

The API took about 15 seconds to start and another five to return the
first forecast. In the second run, the 95th percentile for later requests
rose from 5.028 seconds with one client to 9.363 with two. Throughput
barely changed. I kept those timings as measurements for this VM and
left the question of an acceptable response time open.

## Other Evidence

[Experiment 009](../experiments/009-serving-benchmark.md),
[tests for interrupted runs](../../tests/test_serving_benchmark.py) and
[PR #93](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/93). All 94
requests succeeded. Neither copy stopped within the one-second limit.
Both containers exited with code 137. Docker recorded no out-of-memory event.
