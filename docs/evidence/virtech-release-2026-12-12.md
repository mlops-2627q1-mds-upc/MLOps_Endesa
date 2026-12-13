# Published forecast images on Virtech, 12 December 2026

We built two private Linux amd64 images from the same [reviewed source](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/commit/43ffa8be5495c43eba611893214daa64059deacd). This let us change the image while holding the code, selected model and forecast settings constant. We verified each release by digest. The [earlier exercise](virtech-2026-12-12.md) changed the API code and used a temporary registry.

## From validation to startup

[Release validation](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009274205) retrieved the data and checkpoint from DagsHub. Identity checks, data configuration, data validation, minimum functionality and directional tests passed. Both builds used that validation attempt. GitHub reported private visibility for the package after each publication. We checked the SHA-256 of every downloaded Actions ZIP against GitHub's artifact metadata, then verified the two release manifests with the repository's verification command.

| Run, attempt 1 | Actions artifact | SHA-256 of the archived evidence |
| --- | --- | --- |
| [Validation](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009274205) | 16631966222 | `0ae23e568494955c2787521b5a9ba0c8517bb198f2506729b8eedc36a11df9d8` |
| [First build](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009637242) | 16631338938 | `ebb7a31d356c2b82bfd712ee64b047a1e1972643d5086f9a0afdc00808080542` |
| [Second build](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/actions/runs/49009878739) | 16631732885 | `f27bf89d19e7cff1724c6e604573ee79e4f92939d07991fc5d276d54c3dd2417` |

GitHub lists 12 March 2027 as the expiry date for these three archives. The two tags append the full source commit to the version shown below.

| Version | Manifest digest in `ghcr.io/mlops-2627q1-mds-upc/endesa-forecast` |
| --- | --- |
| `v0.1.0-rc.1` | `sha256:0d33fa90ac19d295b40d838716f42ac445bb03423d6844eb4202402db97aaed4` |
| `v0.1.0-rc.2` | `sha256:53ec292a23b780a4f232aad221d496d621d8992769c97ff52747aba00586893e` |

A separate reader on the Mac verified the registry manifests. Virtech pulled each image by digest. We used the selected model from training run `639eba4cc7e74de08ffab64beee715db` with weights SHA-256 `746f9c3a9b61d452754f461a64c1529b2c07d8327ab8c33f804daa98c94c8cd9`. We checked the complete checkpoint against its DVC directory hash, mounted it read-only and used 2 CPU threads with a 1,800 MiB container limit. The drill used its own loopback port and left the existing API on its original port.

## Upgrade and controlled failure

For [issue #103](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/issues/103), we used [the release controller](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/43ffa8be5495c43eba611893214daa64059deacd/src/deployment/rollout.py) with three separate schema 2 deployments and a shared transaction lock. The controller adopted the running first build, deployed the second and accepted a forecast. For the failure test it started a fresh instance of the first build. We used `--drill-stop-before-forecast` to stop that instance after readiness and before the forecast check. All four requests failed with connection refused.

The controller then restarted the exact second container it had accepted in the preceding upgrade. The container ID, digest, configuration hash and checkpoint matched. The failed deployment returned exit 1 and recorded `failed_recovered`. Recovery had already cleared the pending transaction, so the [runbook](../deployment-release.md) called for no further recovery command.

| Event on 12 December, UTC | Normal upgrade | Controlled failure |
| --- | --- | --- |
| Controller records intent to stop the accepted container | 18:30:08.136 | 18:31:53.799 |
| Docker records a clean stop | 18:30:09.834 | 18:31:55.619 |
| Docker starts the incoming container | 18:30:17.850 | 18:32:03.875 |
| Docker records the deliberate stop after readiness | — | 18:32:24.643 |
| HTTP verification fails | — | 18:32:27.977 |
| Docker restarts the accepted container | — | 18:32:35.174 |
| All four HTTP checks finish on the second build | 18:30:42.766 | 18:32:58.949 |

The accepted containers stopped in 1.70 and 1.82 seconds. Both exited 0 without an out-of-memory kill, within the 20-second limit. From the controller's stop request through the final HTTP check, the normal upgrade took **34.63 seconds**. The failed update took **65.15 seconds** including recovery, of which **30.97 seconds** elapsed after the failed check. The checks include one forecast and an invalid request. These timings bound the interruption on the test port. We did not measure the exact period during which a client could not connect.

## Verification from two machines

We checked the first build, the upgraded service and the restored service from both the VM and a separate Mac client over SSH. Each time, health, readiness and a valid forecast returned 200. A short request returned 422. For Tasmania we used 512 copies of −1.5, then removed one value for the invalid request. All six successful responses had the same 48 medians. Their SHA-256 was `8661e0dd7f1f4865611bbbbe94e28d93acfc3049bbc888f666f066a8c47d5f0e` using Python's `json.dumps(response["p50"], separators=(",", ":")).encode()`. This checks serving consistency on one synthetic input. Measuring forecast accuracy requires observations.

[Pablo checked registry access independently](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/128#pullrequestreview-6314811460) on 12 December. An anonymous request for the RC2 manifest returned `unauthorized`. With his own account he pulled RC2 by digest and verified the Linux amd64 platform, image digest and source revision `43ffa8b`. The startup and forecast checks above ran on Virtech.

At 18:36:10 UTC, the restored API returned metadata and reported `endesa_model_ready 1`. The original service kept the same container ID and zero restarts. Both services passed health and readiness at the end of the drill.

| Receipt | Transaction ID |
| --- | --- |
| Adopt the first build | `c9b7ea4ad073460f8d5b0718be6337c2` |
| Deploy the second build | `3bbde0c9588e4cbb8f1f33b23105c1f3` |
| Induce failure | `fcc012b7120c48e3b041082c9bdf56d7` |
| Restore the second build | `580f9d10cf4f4e1ca90b7e8224914706` |

We retained the operator receipts separately from the public record. The final state was generation 3 with no pending transaction. Its SHA-256 was `aa98c8c0d2264d1be8e8eaac8a0cea11c4f6e89c0667601710950f017c229399`. The two builds exercise replacement and rollback by digest. A release that changes the model or the API will need its own checks.
