# EDN-025: How do we know the previous version is back?

- **Date:** 2026-12-07 (proposal recorded).
- **Milestone:** M5
- **Activity / Topic:** Upgrading and recovering the API (#79)
- **Decision Participants:** Dídac Cayuela. [Pau Adal](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/99#pullrequestreview-5914103267)
  and [Pablo Pérez Cano](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/99#pullrequestreview-6210830522)
  reviewed the procedure and asked for a test on Virtech.
- **Status:** Accepted by the team on Discord. We tested the procedure with two
  published images on 12 December 2026.

## Decision

I required a forecast before switching versions. If the update fails,
we restore the previous container, check its identity and ask for the
same forecast again.

## Rationale

We can prepare two versions on the VM, but only one can serve on our
port at a time. I accepted a short interruption to avoid adding a second
port and routing requests between the two versions.

## AI Involvement

Codex compared ways to run the update. It proposed and implemented a lock
on the VM, a record of unfinished updates and tests that interrupt the
process at different points. With my authorisation it ran the drills on
Virtech. *(Alternative assessment, solution generation and other)*

## Response to AI

I kept both on the VM. If the UPC VPN drops after I stop the API, a
teammate can see where I left off. The lock prevents two people from
trying to recover the same version at once. *(Used as input for further analysis)*

## Assessment of the AI Contribution

Both builds returned the same 48 medians. A forecast alone couldn't tell
me which build was back. We stopped a fresh RC1 after readiness and
before its forecast. The controller restored the accepted RC2 container.
Its ID, image digest, settings and checkpoint all matched. Exit code 1
with `failed_recovered` meant the update had failed and the service
was back. There was no pending transaction.

## Other Evidence

The [rehearsal](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/241a4137a4c829bc22fc35a47479215fb2416f6d/docs/evidence/virtech-2026-12-12.md#recovery-with-a-temporary-registry)
used a temporary registry and a separate script. In the
[published-image drill](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/132ee13b229875f3590450def78eeb016c2e4ced/docs/evidence/virtech-release-2026-12-12.md#upgrade-and-controlled-failure)
our [release controller](../deployment-release.md) took 34.63 seconds
to switch from RC1 to RC2 and verify it. Recovery took 30.97 seconds
from the failed check. I also counted from the request to stop RC2,
because clients wait while the candidate starts. The full 65.15 seconds
through the final checks give an upper bound on the interruption.
