# EDN-022: Choosing a virtual machine on Virtech

- **Date:** 2026-11-11 (recorded).
- **Milestone:** M4
- **Activity / Topic:** Running the API on the university server (#75)
- **Decision Participants:** Dídac Cayuela
- **Status:** Original entry reviewed and merged in [PR #97](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/97#pullrequestreview-6224713493).

## Decision

I chose template 108 for our virtual machine on Virtech. I kept the API
private so we could test it from another computer through SSH.

## Rationale

Our account allowed 24 GiB of disk space. The template with Ubuntu 24.04
needed 30 GiB, whereas the one with Ubuntu 20.04.6 only needed 20 GiB.

## AI Involvement

I used Codex to compare the available templates with our allowance. It also
wrote the scripts to start the API and ran the checks on the virtual machine.
*(Information seeking, alternative generation, alternative assessment,
recommendation, solution generation and other)*

## Response to AI

I could ask for more space or accept an older operating system whose
standard security maintenance had already ended. I chose the smaller
template for the course tests, restricted access to an SSH tunnel and
mounted the model files read-only. *(Used as input for further analysis)*

## Assessment of the AI Contribution

Comparing the templates told me what would fit on the machine. To see if it
worked in practice, we requested a forecast from another computer before and
after restarting the API. Both requests succeeded, although someone still has
to start the API manually after a reboot.

## Other Evidence

[Tests on 2 November](../virtech-deployment.md) and
[PR #94](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/94).
[Canonical](https://ubuntu.com/security/esm) ended standard security maintenance for
Ubuntu 20.04 in May 2025.
