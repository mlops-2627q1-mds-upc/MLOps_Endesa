# EDN-017: When to run the tests that need the trained model

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M5
- **Activity / Topic:** Testing a version before release (#77)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I kept the quick tests on every pull request and required a separate
check of the trained model before publication. That check retrieves the
data and weights, verifies their identities and tests how the model
responds to simple patterns and changes in demand.

## Rationale

A test with made-up predictions can tell us if the API returns the right
format. It can't tell us if another machine can download our model. Running
the full test on every small change would also make each pull request
depend on downloading the data and model.

## AI Involvement

Codex implemented the command and workflow. I used it to investigate
whether the first download exposed a problem in the code. It ran the
local tests and, with my authorisation, the checks on GitHub Actions.
*(Information seeking, alternative generation, alternative assessment,
recommendation, solution generation and other)*

## Response to AI

I kept the 15-minute limit and the existing download code. A second
run could pass with files already on the machine, so I wanted to see
the results with an empty cache. I also needed to check that the GitHub
runner could retrieve the same files.
*(Used as input for further analysis)*

## Assessment of the AI Contribution

The November run on `01984a4` showed that the runner could retrieve the
files. For the December builds I required the result for their exact
commit. On 12 December [release validation](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009274205)
passed for `43ffa8b`. Both published images used that same attempt.

## Other Evidence

[Local test on 2 November](../release-validation.md#local-evidence-on-2-november-2026),
[follow-up on PR #87](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/87#issuecomment-6913851586)
and
[GitHub Actions results](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/43846769820).

On 12 December, Codex ran the checks locally with a fresh download and
repeated them with a populated cache. [Both runs](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/123)
passed the same tests. Only the first showed that we could retrieve the
files from DagsHub. EDN-026 explains which results I chose to share.
