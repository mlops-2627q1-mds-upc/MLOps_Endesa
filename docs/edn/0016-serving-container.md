# EDN-016: Keeping the model files outside the Docker image

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M5
- **Activity / Topic:** Packaging the API (#50)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I chose to package the API and its runtime libraries in the Docker image.
At startup we give the container read-only access to the trained model.

## Rationale

We already track the weights in DVC. Keeping them there avoids copying
them into each build. It also puts an extra step on whoever starts the
container, so I required the API to check the supplied weights before
accepting requests.

## AI Involvement

Codex wrote the Docker configuration, checked which files went into the
image and set up and ran the tests. *(Solution generation and other)*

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
