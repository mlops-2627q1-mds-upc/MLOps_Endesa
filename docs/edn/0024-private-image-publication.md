# EDN-024: How can a teammate tell which version we tested?

- **Date:** 2026-12-07 (proposal recorded).
- **Milestone:** M5.
- **Decision Participants:** Dídac Cayuela. Pablo Pérez Cano reviewed the
  implementation and asked how a teammate would download the image.
- **Status:** Proposed. PR #98 merged the code. The team still needs to
  agree on the first upload.

## Decision

I chose a private package in GitHub Container Registry (GHCR) for the API.
The release manifest links the image digest to the model, prediction
settings and successful validation run for the same commit.

## Rationale

We [keep the weights outside the image](0016-serving-container.md). Two
people could download the same image and get different forecasts because
they loaded different weights. I wanted either of them to be able to trace
a release back to the exact files we tested.

A public image would be easier to download. I chose GHCR so we could
restrict access through our GitHub organisation without running a registry
ourselves.

## AI Involvement

Codex compared registries, wrote the workflow and tested how it handles
package permissions. It pointed out that GitHub can return 404 when a
package is missing or when the account can't see it.
*(Information seeking, alternative assessment and solution generation)*

## Response to AI

A 404 gave me too little information to assume it was safe to upload.
The workflow stops by default. Codex proposed an option for the first
upload that checks the repository and organisation before proceeding.
It still requires GitHub to confirm the package is private after the push.
I left that exception for team review. *(Used as input for further analysis)*

## Assessment of the AI Contribution

The tests showed how the workflow responds to a 404. Pablo's question
requires a separate check. Even if the workflow can publish the image, a
teammate still has to pull it by digest with their own account, load the
recorded model and request a forecast.

## Other Evidence

[Pablo's review of PR #98](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/98#pullrequestreview-6210706759)
and the [publication procedure](../image-publication.md).
