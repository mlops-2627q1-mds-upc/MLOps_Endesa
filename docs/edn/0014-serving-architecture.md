# EDN-014: Where to compare forecasts with actual demand

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M4
- **Activity / Topic:** API design (#74)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I kept forecast generation in the API and put scoring in a separate
program. It sends past demand readings in order and saves each prediction
until the corresponding observation becomes available.

## Rationale

The API gets the last 512 readings with each request, so it doesn't need to
remember what the previous caller sent. When we evaluate a forecast, though,
we have to keep it until we know what demand actually was.

## AI Involvement

Codex helped me compare ways of organising the two programs and drew up the
description of how they communicate. *(Information seeking, alternative
generation, alternative assessment, recommendation and solution generation)*

## Response to AI

I considered what would happen if the API restarted before the next
reading arrived. It can reload the model from disk, but it can't recreate
a caller's history. I chose to keep that history in the replay database.
*(Used as input for further analysis)*

## Assessment of the AI Contribution

With that arrangement we can restart the API without losing track of the
forecasts we still have to evaluate. We can also check for changes in demand
without making users wait for those calculations.

## Other Evidence

[Issue #74](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/74),
[forecast API](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/86) and
[simulation with historical data](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/89).
