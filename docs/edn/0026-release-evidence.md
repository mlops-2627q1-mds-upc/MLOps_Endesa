# EDN-026: Which release results do we need to share?

- **Date:** 2026-12-12.
- **Milestone:** M5
- **Activity / Topic:** Sharing release evidence (#102)
- **Decision Participants:** Dídac Cayuela. Pablo Pérez Cano suggested
  keeping the results in GitHub Actions for 90 days. Pau Adal reviewed
  the workflow in [PR #123](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/123#pullrequestreview-6313661137).
- **Status:** Accepted by the team on Discord. The workflows produced three
  archives on 12 December 2026.

## Decision

I chose to share a short report in our public GitHub repository only
when the release checks pass. I took Pablo's suggestion to keep the
files in Actions for 90 days. That covers submission and review. We keep
the model and data on DagsHub and the image in private GHCR.

## Rationale

I initially agreed to try a private repository for the reports. GitHub
refused the request because members of the course organisation could
only create public repositories. [Pablo pointed out](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/105#pullrequestreview-6303241603)
that the logs would already be public by the time we copied them from
Actions to a private repository.

## AI Involvement

Codex suggested storing the reports on DagsHub. When it found that our
project there was public too, it suggested encryption. It also wrote the
export code and tested which fields went into the report.
*(Alternative generation, recommendation and solution generation)*

## Response to AI

I asked what a reviewer actually needs to check. They need to know which
model passed which tests, on which commit and with what settings. They
don't need the commands or the paths on my machine. I saw no reason to
manage encryption keys for files we could leave out. *(Rejected)*

I asked Codex to export only those fields. The trade-off comes when a
check fails. Actions tells us which step failed and we have to reproduce
it locally to read the full logs.

## Assessment of the AI Contribution

The [export test](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/dc9625734e859e095d0268a90cb81fcac9b61949/tests/test_release_evidence.py#L25-L92)
put a fake credential in several fields. It stayed out of the exported
files, and the report still passed verification. Separate tests rejected
a changed file and a different run attempt on the same commit. That last
check matters because we can rerun a workflow without changing the code.

## Other Evidence

The [release record](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/132ee13b229875f3590450def78eeb016c2e4ced/docs/evidence/virtech-release-2026-12-12.md#from-validation-to-startup)
lists the validation archive and both publication archives, with the run
attempts, file IDs and hashes. On 13 December,
[Pablo verified all three archives](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/102#issuecomment-7675128082)
from a clean checkout of 43ffa8b using his own account. The checks rejected
a changed digest and an RC1 manifest paired with RC2. The archives expire on
12 March 2027. [Issue #102](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/102) tracks retention after that date.
