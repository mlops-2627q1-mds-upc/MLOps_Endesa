"""Verify the public release files using synthetic inputs with fake private values."""

import json
import shutil
import sys
import zipfile

import pytest

from src import release_evidence as export
from src import release_manifest as release
from src import release_validation as validation
from tests.test_release_manifest import (  # pylint: disable=unused-import
    DIRECTIONAL_DIR,
    PUBLIC_FILES,
    RUN_ID,
    receipts,  # noqa: F401
    seal_receipts,
    write_json,
)

PRIVATE = "do-not-share-this-fake-credential"


def _add_local_details(directory):
    report = json.loads((directory / "report.json").read_text())
    report["steps"][0].update(command=[PRIVATE], cwd=PRIVATE, log=PRIVATE)
    report["source"]["github"]["unrelated"] = PRIVATE
    report["identities"]["model"]["training_metadata"] = [PRIVATE]
    write_json(directory / "report.json", report)
    write_json(directory / "identities.json", report["identities"])
    write_json(directory / "data-check/reports/gx_configured.json", {"path": PRIVATE})
    (directory / "retrieve.log").write_text(PRIVATE)
    path = directory / "minimum-functionality.json"
    minimum = json.loads(path.read_text())
    minimum["provenance"]["machine"] = PRIVATE
    minimum["cases"][0]["prediction"] = [PRIVATE]
    write_json(path, minimum)
    path = directory / DIRECTIONAL_DIR / "report.json"
    directional = json.loads(path.read_text())
    directional["plan"]["environment"] = {"local": PRIVATE}
    directional["control"]["median_forecast"] = [PRIVATE]
    write_json(path, directional)
    write_json(path.with_name("plan.json"), directional["plan"])
    validation.write_handoff(directory / "report.json", report)


def test_validation_and_publication_keep_only_verifiable_results(receipts, tmp_path):  # noqa: F811
    _add_local_details(receipts.directory)
    target = tmp_path / "public"
    export.export_validation(receipts.directory, target, root=receipts.root)
    assert (receipts.directory / "retrieve.log").read_text() == PRIVATE
    directory = target / RUN_ID
    files = {f.relative_to(directory).as_posix() for f in directory.rglob("*") if f.is_file()}
    assert files == set(PUBLIC_FILES)
    for name in files:
        data = (directory / name).read_bytes()
        assert PRIVATE.encode() not in data and b"/fixture-only" not in data
    validation.check_handoff(directory / "handoff.json", source_commit=receipts.sha)

    # Simulate the authenticated artifact download with the same files Actions would zip.
    receipts.directory = directory
    seal_receipts(receipts)
    work = tmp_path / "publication"
    run = release.ingest(
        directory / "validation-artifact.zip",
        receipts.api_run,
        receipts.api_artifact,
        receipts.selection,
        work / "release-validation",
    )
    manifest = release.create_manifest(
        run,
        receipts.sha,
        receipts.inspection,
        repository=receipts.repository,
        tag="v1.0.0",
        architecture="amd64",
        root=receipts.root,
    )
    write_json(work / "image-publication/manifest.json", manifest)
    write_json(work / "image-publication/image-inspect.json", {"Env": [PRIVATE]})
    (work / "image-publication/push.log").write_text(PRIVATE)
    output = tmp_path / "published"
    export.export_publication(work, output, root=receipts.root)
    assert list((output / "image-publication").iterdir()) == [
        output / "image-publication/manifest.json"
    ]
    retained = output / "release-validation" / RUN_ID
    release.verify_manifest(manifest, retained, receipts.reference, "amd64", root=receipts.root)
    with zipfile.ZipFile(retained / "validation-artifact.zip") as archive:
        assert all(PRIVATE.encode() not in archive.read(name) for name in archive.namelist())


@pytest.mark.parametrize("failure", ["failed", "tampered", "stale", "mismatched-plan"])
def test_failed_export_never_publishes_partial_files(receipts, monkeypatch, failure):  # noqa: F811
    monkeypatch.setattr(validation, "ROOT", receipts.root)
    monkeypatch.setattr(sys, "argv", ["release-evidence", "validation"])
    work = receipts.root / "temporary"
    directory = work / "release-validation" / RUN_ID
    shutil.copytree(receipts.directory, directory)
    if failure == "failed":
        receipts.report["status"] = "failed"
        write_json(directory / "report.json", receipts.report)
        validation.write_handoff(directory / "report.json", receipts.report)
    elif failure == "tampered":
        (directory / "minimum-functionality.json").write_text("{}")
    elif failure == "mismatched-plan":
        write_json(directory / DIRECTIONAL_DIR / "plan.json", {"unexpected": True})
        validation.write_handoff(directory / "report.json", receipts.report)
    else:
        (work / "public").mkdir()
    with pytest.raises((ValueError, SystemExit)):
        export.main()
    assert not list((work / "public").rglob("*"))


@pytest.mark.skipif(sys.platform == "win32", reason="The release job runs on Linux")
def test_retrieval_log_excludes_provider_diagnostics(tmp_path):
    log = tmp_path / "retrieve.log"
    command = [
        sys.executable,
        "-c",
        f"import sys; print('{PRIVATE}', file=sys.stderr); sys.exit(1)",
        "--retrieve-only",
    ]
    status = validation.run_step(command, cwd=tmp_path, log=log, seconds=10)
    assert status["exit_code"] == 1
    assert log.read_text().strip() == "DVC retrieval exit code: 1"


def test_failure_summary_excludes_commands_and_exception_text(tmp_path, monkeypatch):
    file = tmp_path / "summary.md"
    monkeypatch.setattr(validation, "ROOT", tmp_path)
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(file))
    monkeypatch.setattr(sys, "argv", ["release-evidence", "summary"])
    export.main()
    assert file.read_text().strip() == "No validation report was available."
    write_json(
        tmp_path / "temporary/release-validation" / RUN_ID / "report.json",
        {
            "error": PRIVATE,
            "steps": [
                {"name": "retrieve", "status": "passed", "command": PRIVATE, "wall_seconds": 1.25},
                {"name": "verify", "status": "failed", "log": PRIVATE, "wall_seconds": 2.0},
                {"name": PRIVATE, "status": PRIVATE},
            ],
        },
    )
    export.main()
    assert "| verify | failed | 2.00 |" in file.read_text()
    assert PRIVATE not in file.read_text()
