# EDN-018: What to show when a measurement is missing

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M6
- **Activity / Topic:** Monitoring CPU and memory use (#80)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I decided to leave a gap in the graph and show that the reading is missing
whenever we can't measure CPU or memory use.

## Rationale

If I saw a zero on the CPU graph, I'd assume the API was idle. On my Mac the
API could be answering requests and still have no CPU reading, because the
tool we use to collect it relies on files that Linux provides.

## AI Involvement

I checked with Codex how Prometheus collects the readings on each system. It
wrote the code and alert rules, set up the graphs in Grafana and tested them
locally and in a Linux container. *(Information seeking, alternative
assessment, solution generation and other)*

## Response to AI

I added a separate indication of whether we could read the figures. I also
kept the counts for each copy of the API separate and grouped requests by
route, so a mistyped address wouldn't create another line on the graph.
*(Used as input for further analysis)*

## Assessment of the AI Contribution

Comparing the Mac with the Linux container helped me see what we could report.
Even on Linux the figures only cover the API, so I couldn't use them to say
how much memory the whole server needed.

## Other Evidence

[What each graph measures](../monitoring-service.md) and
[local tests, including an outage and recovery](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/90).

On 12 December, the [Virtech test](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/241a4137a4c829bc22fc35a47479215fb2416f6d/docs/evidence/virtech-2026-12-12.md#outage-and-recovery)
confirmed that Prometheus could read CPU time and memory use. When the test
API stopped, Grafana showed it was down. A temporary receiver got the alert
and the recovery message. Delivery to the team's receiver remains untested.
