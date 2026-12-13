# EDN-013: Making sure the API uses the model we evaluated

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M4
- **Activity / Topic:** Choosing which model to load (#48)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I decided that the API shouldn't start if it can't load the model we chose on
the validation set. We can still use the original Chronos model for
comparison, but we have to select it ourselves.

## Rationale

The problem with switching automatically to the original model is that we'd
still get a forecast. Looking at the values alone, we might never realise we
were testing a different model.

## AI Involvement

Codex implemented the identity checks, isolated random sampling between
requests and wrote the tests. It also ran a forecast with the trained model.
*(Solution generation and other)*

## Response to AI

I chose the same check we use for evaluation. A directory name can stay
the same even when someone replaces its contents. I wanted the hash of the
weights and the training run ID to match the recorded values.
*(Other)*

## Assessment of the AI Contribution

Moving the files to another folder worked, whereas replacing the weights
stopped the model from loading. That distinction mattered because our
computers and the server use different folders.

## Other Evidence

[How the API identifies the model](../inference.md),
[tests](../../tests/test_prediction.py) and
[PR #52](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/52).
