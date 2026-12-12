# EDN-025: How do we know the previous version is back?

- **Date:** 2026-12-07 (proposal recorded).
- **Milestone:** M5.
- **Decision Participants:** Dídac Cayuela. [Pau Adal](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/99#pullrequestreview-5914103267)
  and [Pablo Pérez Cano](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/99#pullrequestreview-6210830522)
  reviewed the procedure and asked for a test on Virtech.
- **Status:** Proposed. PR #99 merged the code. The test with two published
  releases is pending.

## Decision

I proposed checking a forecast before we stop the API on Virtech. If the
update fails, we restore the previous image with its own model and settings,
verify which version is running and repeat the request.

## Rationale

We can prepare both versions on the VM. They share one port, so only one
can serve requests at a time. I accepted an interruption during the switch.
Keeping both live would need a second port and a way to route requests
between them.

## AI Involvement

Codex compared ways to run the update. It proposed and implemented a lock
on the VM, a record of unfinished updates and tests that interrupt the
process at different points. *(Alternative assessment and solution generation)*

## Response to AI

I asked Codex to implement the procedure for review. We connect to Virtech
through the UPC VPN. Keeping the record on the VM means that if I lose the
connection after stopping the API, a teammate can see where I left off and
recover the previous version. *(Used as input for further analysis)*

## Assessment of the AI Contribution

The simulated failures helped check the recovery logic. The
[Virtech test on 12 December](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/241a4137a4c829bc22fc35a47479215fb2416f6d/docs/evidence/virtech-2026-12-12.md#recovery-with-a-temporary-registry)
showed why I also care which container answered. Both builds returned the
same 48 medians for the test request. Comparing forecasts alone would have
missed a switch to the wrong build.

## Other Evidence

On a separate port, a script stopped the candidate just after it reported
ready. The script restored the original container, which returned a
verified forecast 30.1 seconds after the failed check. I'd count the full
58.0 seconds from the stop request because a client also has to wait while
the candidate starts.

That test used a temporary registry. The [next test](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/103)
needs two verified GHCR releases and our [rollout commands](../deployment-release.md).
