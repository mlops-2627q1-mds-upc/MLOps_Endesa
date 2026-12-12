"""Exercise the Actions release boundary with local stubs."""

import json
import os
import subprocess
import sys

import pytest
import yaml

from src import release_manifest as release
from src.ghcr_privacy import DESTINATION

WORKFLOWS = release.ROOT / ".github/workflows"
CONTEXT = "release-context.yml"
SHA = "a" * 40
PRIVATE_OUTPUT = "restricted-provider-output"


@pytest.mark.parametrize(
    "filename,job,kind",
    [
        ("release-validation.yml", "validate", "validation"),
        ("image-publication.yml", "publish", "publication"),
    ],
)
def test_release_jobs_require_main_and_upload_only_sanitized_success(filename, job, kind):
    workflow = yaml.safe_load((WORKFLOWS / filename).read_text())
    assert set(workflow[True]) == {"workflow_dispatch"}
    jobs = workflow["jobs"]
    assert set(jobs) == {"context", job}
    assert jobs["context"] == {"uses": f"./.github/workflows/{CONTEXT}"}
    assert jobs[job]["needs"] == "context"
    steps = jobs[job]["steps"]
    (upload,) = [s for s in steps if s.get("uses", "").startswith("actions/upload-artifact@")]
    stage = steps[steps.index(upload) - 1]
    assert stage.get("if", "success()") == "success()"
    assert f"python -m src.release_evidence {kind}" in stage["run"]
    assert upload["if"] == "success()"
    assert upload["with"] == {
        "name": f"{filename.removesuffix('.yml')}-${{{{ github.run_id }}}}-${{{{ github.run_attempt }}}}",
        "path": "temporary/public/",
        "if-no-files-found": "error",
        "retention-days": 90,
    }
    assert steps[-1]["if"] == "failure()"
    assert "GITHUB_STEP_SUMMARY" in steps[-1]["run"]
    assert not (WORKFLOWS / "evidence-access.yml").exists()


def test_validation_summary_runs_after_a_failed_check():
    workflow = yaml.safe_load((WORKFLOWS / "release-validation.yml").read_text())
    steps = workflow["jobs"]["validate"]["steps"]
    (validation,) = [s for s in steps if "src.release_validation --pull" in s.get("run", "")]
    assert validation["env"] == {
        "DVC_HTTP_USER": "${{ secrets.DVC_HTTP_USER }}",
        "DVC_HTTP_PASSWORD": "${{ secrets.DVC_HTTP_PASSWORD }}",
    }
    summary = steps[steps.index(validation) + 1]
    assert summary["if"] == "always()"
    assert "src.release_evidence summary" in summary["run"]
    assert all(
        validation["env"].keys().isdisjoint(s.get("env", {})) for s in steps if s is not validation
    )


@pytest.mark.skipif(os.name != "posix", reason="Actions runs the gate in Bash")
@pytest.mark.parametrize(
    "overrides,allowed",
    [
        ({}, True),
        ({"GITHUB_REPOSITORY": f"{release.GITHUB_REPOSITORY}-release-evidence"}, False),
        ({"GITHUB_REPOSITORY": "someone/other"}, False),
        ({"GITHUB_REF": "refs/heads/feature"}, False),
        ({"GITHUB_REF": "refs/tags/main"}, False),
        ({"GITHUB_EVENT_NAME": "push"}, False),
        ({"GITHUB_EVENT_NAME": "workflow_call"}, False),
        ({"VISIBILITY": "private"}, False),
        ({"VISIBILITY": "internal"}, False),
        ({"VISIBILITY": ""}, False),
        ({"API_ERROR": "visibility"}, False),
        ({"API_ERROR": "sha"}, False),
        ({"REVIEWED": ""}, False),
        ({"REVIEWED": "b" * 40}, False),
        ({"REVIEWED": "short", "GITHUB_SHA": "short"}, False),
    ],
)
def test_release_gate(overrides, allowed):
    workflow = yaml.safe_load((WORKFLOWS / CONTEXT).read_text())
    assert workflow["permissions"] == {"contents": "read"}
    (step,) = workflow["jobs"]["check"]["steps"]
    # Match the exact endpoint and field. Never invoke the installed CLI.
    stub = """
    gh() {
      printf '%s\n' "$PRIVATE_OUTPUT" >&2
      case "$*" in
        "api repos/$SOURCE_REPO --jq .visibility")
          [[ "$API_ERROR" != visibility ]] && echo "$VISIBILITY" ;;
        "api repos/$SOURCE_REPO/commits/main --jq .sha")
          [[ "$API_ERROR" != sha ]] && echo "$REVIEWED" ;;
        *) return 2 ;;
      esac
    }
    """
    result = subprocess.run(
        ["/bin/bash", "-c", stub + step["run"]],
        env={
            "SOURCE_REPO": release.GITHUB_REPOSITORY,
            "GITHUB_REPOSITORY": release.GITHUB_REPOSITORY,
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_SHA": SHA,
            "REVIEWED": SHA,
            "VISIBILITY": "public",
            "API_ERROR": "",
            "PRIVATE_OUTPUT": PRIVATE_OUTPUT,
            **overrides,
        },
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode == 0) == allowed, result.stderr
    assert PRIVATE_OUTPUT not in result.stdout + result.stderr


@pytest.mark.skipif(os.name != "posix", reason="Actions runs these steps in Bash")
@pytest.mark.parametrize("exit_code", [0, 1])
@pytest.mark.parametrize(
    "filename,job,step_name",
    [
        ("release-validation.yml", "validate", "Retrieve and validate selected artifacts"),
        ("release-validation.yml", "validate", "Summarize validation checks"),
        ("release-validation.yml", "validate", "Prepare sanitized validation evidence"),
        (
            "image-publication.yml",
            "publish",
            "Retrieve the selected successful validation attempt and artifact",
        ),
        (
            "image-publication.yml",
            "publish",
            "Check selected GHCR package identity and privacy before building",
        ),
        ("image-publication.yml", "publish", "Authenticate to the selected GHCR destination"),
        ("image-publication.yml", "publish", "Build the allowlisted locked CPU image"),
        ("image-publication.yml", "publish", "Recheck evidence and publish the versioned image"),
        ("image-publication.yml", "publish", "Prepare sanitized publication evidence"),
    ],
)
def test_release_commands_suppress_private_output(tmp_path, filename, job, step_name, exit_code):
    workflow = yaml.safe_load((WORKFLOWS / filename).read_text())
    (step,) = [s for s in workflow["jobs"][job]["steps"] if s.get("name") == step_name]
    stub = """
    private_command() {
      printf '%s\n' "$PRIVATE_OUTPUT"
      printf '%s\n' "$PRIVATE_OUTPUT" >&2
      return "$EXIT_CODE"
    }
    uv() { private_command; }
    docker() { private_command; }
    gh() { private_command; }
    timeout() { shift; "$@"; }
    """
    (tmp_path / "temporary/image-publication").mkdir(parents=True)
    result = subprocess.run(
        ["/bin/bash", "-e", "-c", stub + step["run"]],
        env={
            "PRIVATE_OUTPUT": PRIVATE_OUTPUT,
            "EXIT_CODE": str(exit_code),
            "GITHUB_REPOSITORY": release.GITHUB_REPOSITORY,
            "GITHUB_ACTOR": "synthetic-publisher",
            "SOURCE_SHA": SHA,
            "IMAGE_REPOSITORY": DESTINATION,
            "IMAGE_TAG": f"v0.1.0-{SHA}",
            "FIRST_PUBLICATION": "false",
            "VALIDATION_DIR": "temporary/release-validation/" + "a" * 32,
            "VALIDATION_RUN_ID": "1",
            "VALIDATION_ATTEMPT": "1",
            "VALIDATION_ARTIFACT_ID": "2",
            "VALIDATION_ARTIFACT_DIGEST": "sha256:" + "a" * 64,
            "WORKFLOW_TOKEN": "synthetic-workflow-token",
        },
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == exit_code
    assert result.stdout == result.stderr == ""


@pytest.mark.parametrize(
    "invalid",
    [
        None,
        "source_sha",
        "validation_run_attempt",
        "release_version",
        "image_repository",
        "validation_artifact_digest",
    ],
)
def test_dispatch_exposes_only_checked_values(tmp_path, invalid):
    workflow = yaml.safe_load((WORKFLOWS / "image-publication.yml").read_text())
    job = workflow["jobs"]["publish"]
    assert set(job["env"]) == {"FIRST_PUBLICATION"}
    (script,) = (s["run"] for s in job["steps"] if "GITHUB_EVENT_PATH" in s.get("run", ""))
    code = script.split("<<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
    inputs = {
        "source_sha": SHA,
        "image_repository": DESTINATION,
        "release_version": "v1.0.0",
        "validation_run_attempt": "1",
        "validation_run_id": "2",
        "validation_artifact_id": "3",
        "validation_artifact_digest": "sha256:" + "b" * 64,
    }
    if invalid:
        inputs[invalid] = PRIVATE_OUTPUT + "\nUNEXPECTED=value"
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"inputs": inputs}))
    output = tmp_path / "env"
    run = subprocess.run(
        [sys.executable, "-c", code],
        cwd=release.ROOT,
        capture_output=True,
        text=True,
        check=False,
        env={
            **os.environ,
            "GITHUB_EVENT_PATH": str(event),
            "GITHUB_ENV": str(output),
            "GITHUB_SHA": SHA,
        },
    )
    assert PRIVATE_OUTPUT not in run.stdout + run.stderr
    if invalid:
        assert run.returncode != 0 and not output.exists()
    else:
        assert run.returncode == 0
        assert f"IMAGE_TAG=v1.0.0-{SHA}" in output.read_text().splitlines()
