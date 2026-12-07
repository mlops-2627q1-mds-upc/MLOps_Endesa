# EDN-025: Use a target-local deployment and rollback transaction

- **Date:** 2026-12-07 (proposal recorded).
- **Milestone:** M5.
- **Decision Participants:** Dídac Cayuela scoped the release transaction.
  Pau Adal and Pablo Pérez Cano reviewed the design and requested a drill
  with the real release.
- **Status:** Proposed decision record. The implementation was reviewed and
  merged in PR #99. Team assessment and the real Virtech drill are pending.

## Decision

Run release changes on the target under one persistent lock. Verify the baseline
forecast, record the pending swap and require a clean stop before starting the
candidate. If the candidate fails its forecast check, restore the pinned
baseline image, checkpoint and settings and verify another forecast.

## Rationale

Virtech has one service VM and one loopback port available to this deployment.
A stop/start swap creates a service interruption and fits that constraint.
Parallel slots would require a second port and routing. A hosted deployment
runner would need an approved route to the private course network. Keeping the
transaction and recovery state on the VM lets the operator resume after an
interrupted attempt.

## AI Involvement

Alternative assessment and solution generation. Codex helped compare the
deployment options and implement the lock, ownership checks, state transitions
and controlled failure tests.

## Response to AI

Dídac used the target-local procedure in the implementation. Pau and Pablo
asked for a live test with the published image, including a clean baseline stop
and a forecast from the restored baseline.

## Assessment of the AI Contribution

Fixture tests exercised the transaction and recovery paths. The target drill
will measure the interruption, verify the clean stop and check recovery with
the selected model. The team will assess the procedure with that evidence.

## Other Evidence

- [Rollback implementation and review](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/99#pullrequestreview-6210830522).
- [Deployment runbook](../deployment-release.md) and [Virtech drill issue](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/103).
