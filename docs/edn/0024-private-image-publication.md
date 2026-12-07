# EDN-024: Bind private image publication to the validation run

- **Date:** 2026-12-07 (proposal recorded).
- **Milestone:** M5.
- **Decision Participants:** Dídac Cayuela proposed the private GHCR release.
  Pablo Pérez Cano reviewed it and raised the first release's freeze, reader
  access and evidence retention.
- **Status:** Proposed decision record. The implementation was reviewed and
  merged in PR #98. Team agreement on the first-publication policy is pending.

## Decision

Publish one private image for the validated source commit. The workflow binds
the image digest to the selected checkpoint, serving configuration and successful
Actions validation. Normal publication requires observed private metadata. The
proposed first-publication procedure allows an explicit, default-off bootstrap
only after authenticating the expected repository and organization. The workflow
requires private metadata after the push before it writes a successful manifest.

## Rationale

A private package limits who can pull the published runtime. A public package
would simplify retrieval at the cost of broader access. Another registry would
require the team to arrange its own hosting and credentials. The manifest ties
the release to the exact code, model and test evidence. A tag alone carries none
of those validation results.

## AI Involvement

Alternative assessment and solution generation. Codex helped compare publication
options and implement the workflow, manifest verifier and privacy checks. It also
checked the reader-credential procedure against GitHub's documentation.

## Response to AI

Dídac used the proposed bindings and private checks in the implementation. Pablo
asked for a freeze plan, named reader credentials and a shared evidence archive.

## Assessment of the AI Contribution

The implementation has reviewed fixture and workflow checks. The group still
needs to assess the bootstrap procedure. The first publication and an independent
pull will establish the actual visibility and reader access.

## Other Evidence

- [Publication implementation and review](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/98#pullrequestreview-6210706759).
- [Publication runbook](../image-publication.md) and [evidence archive issue](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/102).
