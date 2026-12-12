# EDN-017: When to run the tests that need the trained model

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M5
- **Activity / Topic:** Testing a version before release (#77)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I kept the quick tests on every pull request. Before a release we also
download the data and the model, check the data and test how the model
responds to simple patterns and changes in demand.

## Rationale

A test with made-up predictions can tell us if the API returns the right
format. It can't tell us if another machine can download our model. Running
the full test on every small change would also make each pull request
depend on downloading the data and model.

## AI Involvement

I went through the options with Codex. After it wrote and tested the command,
we looked at the results together to see whether the download code needed any
changes.
*(Information seeking, alternative generation, alternative assessment,
recommendation, solution generation and other)*

## Response to AI

The test downloaded all 15 items from DVC even when we started without a local
copy. I kept the code and the 15-minute limit. What I still wanted to check
was whether GitHub Actions could do the same. *(Used as input for further
analysis)*

## Assessment of the AI Contribution

A successful download on my computer only told me that my account had access.
On 16 November, GitHub Actions also downloaded the files and passed the tests
for version `01984a4`. We have to repeat them for the version we release.

## Other Evidence

[Local test on 2 November](../release-validation.md#local-evidence-on-2-november-2026),
[follow-up on PR #87](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/87#issuecomment-6913851586)
and
[GitHub Actions results](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/43846769820).

On 12 December, Codex ran the checks locally with a fresh download and
repeated them with a populated cache. [Both runs](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/123)
passed the same tests. Only the first showed that we could retrieve the
files from DagsHub. EDN-026 explains which results I chose to share.
