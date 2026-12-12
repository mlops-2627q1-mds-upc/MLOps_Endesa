# EDN-026: Which release results do we need to share?

- **Date:** 2026-12-12.
- **Milestone:** M5.
- **Decision Participants:** Dídac Cayuela. Pablo Pérez Cano suggested
  keeping the results in GitHub Actions for 90 days.
- **Status:** [Pau Adal reviewed the workflow](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/123#pullrequestreview-6313661137)
  and the team merged it in PR #123.
  We still need to run the workflow on the agreed release commit.

## Decision

I chose to run the release checks in our public GitHub repository and
share a short report only when they pass. Keeping it in Actions for 90
days covers submission and review. The model and data stay on DagsHub.
The private image proposal in EDN-024 still stands.

## Rationale

I initially agreed to try a private repository for the reports. GitHub
refused the request because members of the course organisation can only
create public repositories. [Pablo pointed out](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/105)
that our plan would expose the logs as soon as Actions uploaded them.
Moving a copy into a private repository afterwards wouldn't help.

## AI Involvement

Codex suggested storing the reports on DagsHub. When it found that our
project there was public too, it suggested encryption. It also wrote the
export code and tested which fields went into the report.
*(Alternative generation, recommendation and solution generation)*

## Response to AI

I asked why the whole report needed to be private. A reviewer needs to
know which model passed which checks, on which commit and with what
settings. They don't need the commands or the paths on my machine.

I saw no reason to manage encryption keys for files we didn't need to
share. *(Rejected)*

I took Pablo's suggestion and asked Codex to build the report from the
fields a reviewer needs. When a check fails, Actions tells us which step
failed. We have to reproduce it locally to read the full logs.

## Assessment of the AI Contribution

The [export test](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/dc9625734e859e095d0268a90cb81fcac9b61949/tests/test_release_evidence.py#L25-L92)
put a fake credential in several fields. It stayed out of the exported
files, and the report still passed verification. Separate tests rejected
a changed file and a different run attempt on the same commit. That last
check matters because we can rerun a workflow without changing the code.

## Other Evidence

[Checks on the run and its files](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/dc9625734e859e095d0268a90cb81fcac9b61949/tests/test_release_manifest.py#L543-L640)
and the [planned independent download](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/102#issuecomment-7653000201).
