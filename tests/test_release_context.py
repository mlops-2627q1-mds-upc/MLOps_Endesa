"""Exercise the actual Actions gate without GitHub, credentials or uploads."""

import os
import subprocess

import pytest
import yaml

from src import release_manifest as release

WORKFLOWS = release.ROOT / ".github/workflows"
CONTEXT = "release-context.yml"
SHA = "a" * 40


@pytest.mark.parametrize(
    "filename,job",
    [
        ("release-validation.yml", "validate"),
        ("image-publication.yml", "publish"),
        ("evidence-access.yml", "probe"),
    ],
)
def test_release_jobs_require_the_private_context(filename, job):
    workflow = yaml.safe_load((WORKFLOWS / filename).read_text())
    assert set(workflow[True]) == {"workflow_dispatch"}
    jobs = workflow["jobs"]
    assert set(jobs) == {"context", job}
    assert jobs["context"] == {"uses": f"./.github/workflows/{CONTEXT}"}
    assert jobs[job]["needs"] == "context"
    assert jobs[job].get("if") in (None, "github.ref == 'refs/heads/main'")
    uploads = [
        s for s in jobs[job]["steps"] if s.get("uses", "").startswith("actions/upload-artifact@")
    ]
    assert len(uploads) == 1 and uploads[0]["if"] == "always()"


@pytest.mark.skipif(os.name != "posix", reason="Actions runs the probe in Bash")
@pytest.mark.parametrize("fail", ["false", "true"])
def test_access_probe_keeps_a_distinct_synthetic_receipt(tmp_path, fail):
    workflow = yaml.safe_load((WORKFLOWS / "evidence-access.yml").read_text())
    create, upload = workflow["jobs"]["probe"]["steps"]
    assert create["env"] == {"FAIL_PROBE": "${{ inputs.fail }}"}
    result = subprocess.run(
        ["/bin/bash", "-c", create["run"]], env={"FAIL_PROBE": fail}, cwd=tmp_path, check=False
    )
    assert result.returncode == int(fail == "true")
    assert upload["with"]["name"].startswith("access-probe-")
    assert (tmp_path / upload["with"]["path"]).read_text().strip().endswith(f"= {fail}")


@pytest.mark.skipif(os.name != "posix", reason="Actions runs the gate in Bash")
@pytest.mark.parametrize(
    "overrides,allowed",
    [
        ({}, True),
        ({"GITHUB_REPOSITORY": release.GITHUB_REPOSITORY}, False),
        ({"GITHUB_REPOSITORY": "someone/other"}, False),
        ({"GITHUB_REF": "refs/heads/feature"}, False),
        ({"VISIBILITY": "public"}, False),
        ({"VISIBILITY": "internal"}, False),
        ({"VISIBILITY": ""}, False),
        ({"API_ERROR": "1"}, False),
        ({"REVIEWED": ""}, False),
        ({"REVIEWED": "b" * 40}, False),
        ({"REVIEWED": "short", "GITHUB_SHA": "short"}, False),
    ],
)
def test_private_release_gate(overrides, allowed):
    workflow = yaml.safe_load((WORKFLOWS / CONTEXT).read_text())
    assert workflow["permissions"] == {"contents": "read"}
    (step,) = workflow["jobs"]["check"]["steps"]
    # Match the exact endpoint and field. Never invoke the installed CLI.
    stub = """
    gh() {
      if [[ -n "$API_ERROR" ]]; then return 1; fi
      case "$*" in
        "api repos/$EXPECTED_REPO --jq .visibility") echo "$VISIBILITY" ;;
        "api repos/$SOURCE_REPO/commits/main --jq .sha") echo "$REVIEWED" ;;
        *) return 2 ;;
      esac
    }
    """
    result = subprocess.run(
        ["/bin/bash", "-c", stub + step["run"]],
        env={
            "EXPECTED_REPO": release.EVIDENCE_REPOSITORY,
            "SOURCE_REPO": release.GITHUB_REPOSITORY,
            "GITHUB_REPOSITORY": release.EVIDENCE_REPOSITORY,
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_SHA": SHA,
            "REVIEWED": SHA,
            "VISIBILITY": "private",
            "API_ERROR": "",
            **overrides,
        },
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode == 0) == allowed, result.stderr
