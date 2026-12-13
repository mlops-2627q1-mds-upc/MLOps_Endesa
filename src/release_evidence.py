"""Prepare the files a successful release job can share on the public project."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from src import release_manifest as manifest
from src import release_validation as validation


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")


def _only(record: dict, *keys: str) -> dict:
    return {key: record[key] for key in keys}


def _model_check(record: dict) -> dict:
    return {
        "model": _only(record["model"], "source", "sha256", "training_run_id"),
        "settings": _only(record["settings"], "seed", "num_samples", "device", "cpu_threads"),
        "sampling": _only(record["sampling"], "temperature", "top_k", "top_p"),
    }


def _checks(source: Path, target: Path) -> None:
    data = "data-check/reports/validation.json"
    _write(
        target / data,
        _only(
            _read(source / data),
            "success",
            "failed_expectations",
            "evaluated_expectations",
            "failures",
        ),
    )

    name = "minimum-functionality.json"
    minimum = _read(source / name)
    _write(
        target / name,
        {
            **_only(minimum, "status", "exit_code", "within_budget"),
            **_model_check(minimum),
            "provenance": _only(minimum["provenance"], "git_commit", "git_dirty"),
            "protocol": _only(minimum["protocol"], "cases"),
            "cases": [_only(case, "case_id", "status") for case in minimum["cases"]],
        },
    )

    (path,) = source.glob("directional/*/plan.json")
    if not re.fullmatch(manifest.VALIDATION_RUN_ID, path.parent.name):
        raise ValueError("Invalid directional run ID")
    report = _read(path.with_name("report.json"))
    plan = _read(path)
    if report["plan"] != plan:
        raise ValueError("The directional report differs from the original plan")
    public_plan = {
        **_only(
            plan,
            "git_commit",
            "git_dirty",
            "cases",
            "minimum_response_fraction",
            "control_max_absolute_difference",
        ),
        **_model_check(plan),
    }
    directory = target / "directional" / path.parent.name
    _write(directory / "plan.json", public_plan)
    _write(
        directory / "report.json",
        {
            **_only(report, "status", "success"),
            "plan": public_plan,
            "control": _only(report["control"], "passed"),
            "cases": [_only(case, "case_id", "passed") for case in report["cases"]],
        },
    )


def _source(record: dict) -> dict:
    github = _only(record["github"], *validation.GITHUB_FIELDS)
    repo = manifest.GITHUB_REPOSITORY
    if any(v is not None for v in github.values()) and (
        github["GITHUB_REPOSITORY"] != repo
        or github["GITHUB_SHA"] != record["git_commit"]
        or github["GITHUB_WORKFLOW_REF"]
        != f"{repo}/{manifest.VALIDATION_WORKFLOW}@refs/heads/main"
        or not all(
            re.fullmatch(r"[1-9][0-9]{0,19}", github[key])
            for key in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")
        )
    ):
        raise ValueError("Unexpected validation workflow identity")
    return {**_only(record, "git_commit", "git_tree", "git_dirty", "sha256"), "github": github}


def export_validation(source: Path, output: Path, *, root: Path) -> None:
    """Check the original handoff and regenerate its hashes over the public copy."""
    report = _read(source / "report.json")
    run_id = report["run_id"]
    if not re.fullmatch(manifest.VALIDATION_RUN_ID, run_id):
        raise ValueError("Invalid validation run ID")
    sha = report["source"]["git_commit"]
    handoff = validation.check_handoff(source / "handoff.json", source_commit=sha)
    identities = _read(source / "identities.json")
    if identities != report["identities"]:
        raise ValueError("The validation report and artifact identities differ")
    public_ids = {
        "model": _only(identities["model"], "sha256", "training_run_id"),
        "artifacts": {name: {"md5": row["md5"]} for name, row in identities["artifacts"].items()},
    }
    public = {
        **_only(report, "schema_version", "run_id", "budgets_seconds", "executed_params_sha256"),
        **handoff["outcome"],
        "source": _source(report["source"]),
        "identities": public_ids,
    }
    for field in ("started_utc", "finished_utc"):
        public[field] = datetime.fromisoformat(public[field]).isoformat()
    target = output / run_id
    target.mkdir(parents=True, exist_ok=False)
    _write(target / "report.json", public)
    _write(target / "identities.json", public_ids)
    params = validation.cpu_parameters(root)
    if (source / "params-cpu2.yaml").read_text(encoding="utf-8") != params:
        raise ValueError("Executed parameters do not match the tracked CPU configuration")
    (target / "params-cpu2.yaml").write_text(params, encoding="utf-8")
    _checks(source, target)
    validation.write_handoff(target / "report.json", public)
    manifest.validated_reports(target, sha, root=root)


def export_publication(work: Path, output: Path, *, root: Path) -> None:
    """Keep the verified inputs and manifest, excluding raw API and Docker responses."""
    path = Path("image-publication/manifest.json")
    record = _read(work / path)
    run_id = record["validation"]["run_id"]
    if not re.fullmatch(manifest.VALIDATION_RUN_ID, run_id):
        raise ValueError("Invalid validation run ID")
    directory = Path("release-validation") / run_id
    manifest.verify_manifest(
        record, work / directory, record["image"]["reference"], "amd64", root=root
    )
    _write(output / path, record)
    for name in (*record["validation"]["evidence_sha256"], "validation-artifact.zip"):
        dest = output / directory / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(work / directory / name, dest)


def _summary(work: Path) -> str:
    """Only print known stage names, outcomes and elapsed times, even for failed runs."""
    reports = list((work / "release-validation").glob("*/report.json"))
    if len(reports) != 1:
        return "No validation report was available."
    steps = _read(reports[0]).get("steps", [])
    rows = ["| Check | Result | Seconds |", "| --- | --- | ---: |"]
    for expected, step in zip(validation.BUDGETS, steps):
        if step.get("name") != expected:
            break
        status = step.get("status")
        if status not in ("passed", "failed", "timeout"):
            status = "incomplete"
        seconds = step.get("wall_seconds")
        elapsed = f"{seconds:.2f}" if isinstance(seconds, (float, int)) else "—"
        rows.append(f"| {expected} | {status} | {elapsed} |")
    return "\n".join(rows) if len(rows) > 2 else "No validation step completed."


def main() -> None:
    """Use a fresh upload directory so earlier jobs cannot contribute files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("validation", "publication", "summary"))
    args = parser.parse_args()
    work = validation.ROOT / "temporary"
    if args.kind == "summary":
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as stream:
            print(_summary(work), file=stream)
        return
    output = work / "public"
    if output.exists():
        parser.error("Use a fresh upload directory")
    with TemporaryDirectory(dir=work) as staging:
        target = Path(staging) / "checked"
        if args.kind == "validation":
            (report,) = (work / "release-validation").glob("*/report.json")
            export_validation(report.parent, target, root=validation.ROOT)
        else:
            export_publication(work, target, root=validation.ROOT)
        target.rename(output)


if __name__ == "__main__":
    main()
