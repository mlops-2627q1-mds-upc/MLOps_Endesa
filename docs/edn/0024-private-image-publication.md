# EDN-024: How can a teammate tell which version we tested?

- **Date:** 2026-12-07 (proposal recorded).
- **Milestone:** M5
- **Activity / Topic:** Publishing the forecast API (#78)
- **Decision Participants:** Dídac Cayuela. Pablo Pérez Cano reviewed the
  implementation and asked how a teammate would download the image.
- **Status:** Accepted by the team on Discord. We published two private images on
  12 December 2026.

## Decision

I chose a private package in GitHub Container Registry (GHCR). To let a
teammate reproduce a release, I put the image digest, the model identity,
the prediction settings and the validation run for that commit together
in the release manifest.

## Rationale

We [keep the weights outside the image](0016-serving-container.md). Two
people can pull the same image and get different forecasts if they load
different weights. A public image would be easier to download, but with
GHCR we could manage access through our existing GitHub organisation.

## AI Involvement

I used Codex to compare registries. It wrote the workflow and tested how
it handles permissions. It pointed out that GitHub can return 404 both
when a package is missing and when the account can't see it. With my
authorisation, Codex ran both publications.
*(Information seeking, alternative assessment, solution generation and other)*

## Response to AI

A 404 gave me too little information to allow an automatic upload. I kept
the default behaviour of stopping there. For a first upload I retained
the exception Codex suggested. The operator has to enable it explicitly
and the workflow checks the repository and organisation before proceeding. After the push the workflow still has to confirm that the
package is private. *(Used as input for further analysis)*

## Assessment of the AI Contribution

The tests covered the ambiguous 404. [Pablo's question](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/98#pullrequestreview-6210706759)
needed a check with a different account. GitHub reported both builds
as private. An anonymous request for the second build failed, and
[Pablo pulled it by digest](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/128#pullrequestreview-6314811460)
with his own account. He verified the digest and source commit. On
Virtech we loaded the selected model and got a forecast from each build.

## Other Evidence

[Publication procedure](../image-publication.md) and
[validation, digests and startup checks](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/132ee13b229875f3590450def78eeb016c2e4ced/docs/evidence/virtech-release-2026-12-12.md#from-validation-to-startup).
