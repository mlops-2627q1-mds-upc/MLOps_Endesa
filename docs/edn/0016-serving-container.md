# EDN-016: Keeping the model files outside the Docker image

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M5
- **Activity / Topic:** Packaging the API (#50)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I proposed putting the API and the libraries it needs in the Docker image.
When we start the container, we give it read-only access to the trained model.

## Rationale

We already keep each version of the trained model in DVC, so I saw little
point in copying it into every image. We only need to include enough
information to check that the person running the API supplied the right files.

## AI Involvement

Codex helped me compare the two options, wrote the Docker configuration and
checked which files went into the image. It also set up and ran the tests.
*(Alternative assessment, solution generation and other)*

## Response to AI

I left out the libraries we only use for training. I also kept the test model
outside the image so the API couldn't use it by mistake. *(Other)*

## Assessment of the AI Contribution

I wanted to know what would happen if someone downloaded the image and forgot
the model files. The normal command stopped with error code 3, while the
separate test command still let us check the API.

## Other Evidence

[Docker tests](../container.md),
[PR #88](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/88) and
[test with the model on Virtech](../virtech-deployment.md).
