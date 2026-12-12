# EDN-015: Loading the model once when the API starts

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M4
- **Activity / Topic:** Starting and testing the API (#49)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

Since every request uses the same model, I decided to load it once when the
API starts. We then use it to predict the next 48 half-hour periods from the
last 512 readings.

## Rationale

I didn't want users to wait for the model to load every time they asked for a
forecast. Loading it as soon as Python imports the code would also make it
difficult to test what happens when the files are missing.

## AI Involvement

I compared both options with Codex, which wrote the code to start the API,
check requests and handle errors. It also wrote the tests and sent a request
to the API with the trained model. *(Alternative assessment, solution
generation and other)*

## Response to AI

I kept the option of using a substitute that returns a known forecast. That
way, we could run the same API tests without downloading the model each time.
*(Other)*

## Assessment of the AI Contribution

In one of the tests, the prediction deliberately took longer. We could still
ask the API whether it was ready and get a reply while we waited for the
forecast.

## Other Evidence

[API tests](../../tests/test_api.py), [request with the trained model](../api.md) and
[PR #86](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/86).
