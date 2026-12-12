"""Build local draft PDFs from TeX and versioned evidence, without inference."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urljoin
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs" / "delivery"
REPO_URL = "https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa"
MAIN_SOURCE = "1f10222105a88f40be98ffe0f0c097376fa86c66"
MAIN_CI_RUN = "47864901526"
EVIDENCE = (
    "monitoring/quality/validation-subset.json",
    "docs/evidence/serving-benchmark-2026-11-02.json",
    "monitoring/scenarios/local-evidence-2026-11-12.json",
    "monitoring/drift/seasonal-control-2026-12-05.json",
    "monitoring/scenarios/docker-outage-reproduction-2026-12-06.json",
)
BEHAVIOUR = (
    "docs/evidence/issue-54-minimum-functionality.json",
    "docs/evidence/selected-checkpoint-2026-10-17/minimum-functionality.json",
)
DOCUMENTS = (
    "README.md",
    "CONTRIBUTING.md",
    "docs/final-delivery.md",
    "docs/replication.md",
    "docs/requirements.md",
    "docs/DATASET_CARD.md",
    "docs/MODEL_CARD.md",
    "docs/rubric-evidence.md",
    "docs/edn/README.md",
    "docs/api.md",
    "docs/container.md",
    "docs/release-validation.md",
    "docs/image-publication.md",
    "docs/virtech-deployment.md",
    "docs/deployment-release.md",
    "docs/monitoring-service.md",
    "docs/monitoring-scenarios.md",
    "docs/replay.md",
    "docs/drift.md",
    "docs/forecast-quality.md",
)


def digest(path: Path) -> str:
    """Return the SHA-256 of a bounded document or evidence input."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(args: list[str], *, cwd: Path = ROOT) -> str:
    """Run a read-only metadata or validation command."""
    return subprocess.check_output(args, cwd=cwd, text=True, timeout=60).strip()


def write_report_comparisons(output: Path, states: list[dict]) -> None:
    """Compare matched observations and the two saved synthetic forecast series."""
    api = (ROOT / "docs/api.md").read_text()
    response = json.loads(api.split("```json\n", 1)[1].split("```", 1)[0])
    with (output / "forecast.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("step", "lo", "median", "hi"))
        series = zip(response["p10"], response["p50"], response["p90"], strict=True)
        for step, (lo, median, hi) in enumerate(series, 1):
            writer.writerow((step, lo, median, hi))

    rows = []
    total = covered = 0
    for row in states:
        model, baseline = row["selected"], row["seasonal_lag48"]
        count = row["matched_steps"]
        inside = model["empirical_coverage"] * count
        if count != 1440 or row["pending_steps"] or abs(inside - round(inside)) > 1e-8:
            raise ValueError("Expected 30 complete, scored 48-step forecasts per state")
        total += count
        covered += round(inside)
        rows.append(
            f"{row['state']} & {baseline['mase']:.3f} & {model['mase']:.3f}"
            f" & {model['mae']:.1f} & {model['mean_interval_width']:.1f}"
            f" & {round(inside):,}" + r" \\"
        )
    (output / "replay-table.tex").write_text(
        "\\newcommand{\\replayrows}{%\n" + "\n".join(rows) + "}\n"
    )
    (output / "replay-values.tex").write_text(
        rf"\newcommand{{\Within}}{{{covered:,}}}" + "\n"
        rf"\newcommand{{\Scored}}{{{total:,}}}" + "\n"
        rf"\newcommand{{\Empirical}}{{{100 * covered / total:.2f}}}" + "\n"
    )

    base, tuned = (json.loads((ROOT / path).read_text()) for path in BEHAVIOUR)
    for field in (
        "protocol_sha256",
        "settings",
        "sampling",
        "seed_scope",
        "dtype",
        "point_statistic",
    ):
        if base[field] != tuned[field]:
            raise ValueError(f"Different minimum-functionality settings: {field}")
    pairs = list(zip(base["cases"], tuned["cases"], strict=True))
    for raw, selected in pairs:
        if raw["case_id"] != selected["case_id"] or raw["target"] != selected["target"]:
            raise ValueError("Unmatched minimum-functionality cases")
    patterns = [(a, b) for a, b in pairs if a["amplitude"]]
    if len(patterns) != 6 or not all(a["mae"] < b["mae"] for a, b in patterns):
        raise ValueError("Revisit the report's comparison on repeating patterns")
    raw, selected = next(
        pair for pair in patterns if pair[0]["case_id"] == "pattern-level-1000-amplitude-500"
    )
    with (output / "pattern.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("step", "base", "selected"))
        series = zip(raw["target"], raw["prediction"], selected["prediction"], strict=True)
        for step, (target, pre, post) in enumerate(series, 1):
            writer.writerow((step, abs(pre - target), abs(post - target)))


def write_chart_data(output: Path) -> None:
    """Derive every measured chart mark from the versioned records."""
    quality, benchmark, scenarios, seasonal, reproduction = (
        json.loads((ROOT / name).read_text()) for name in EVIDENCE
    )
    states = quality["by_state"]
    if len(states) != 5 or any(row["forecast_count"] != 30 for row in states):
        raise ValueError("Coverage figure requires the declared five-state subset")
    write_report_comparisons(output, states)
    with (output / "coverage.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("index", "state", "coverage"))
        for index, row in enumerate(states):
            writer.writerow((index, row["state"], row["selected"]["empirical_coverage"] * 100))
    with (output / "latency.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("index", "discovery", "confirmation"))
        for index, phase in enumerate(("warm_c1", "warm_c2")):
            values = [
                benchmark["runs"][run]["phases"][phase] for run in ("discovery", "confirmation")
            ]
            if any(row["attempts"] != 20 or row["errors"] != 0 for row in values):
                raise ValueError("Latency figure requires the declared 20-request phases")
            writer.writerow((index, *(row["p95_seconds"] for row in values)))
    outage = next(
        row for row in scenarios["records"] if row["run"] == "docker-final-service-unavailable-01"
    )
    if outage["status"] != "passed" or outage["engine"] != "docker":
        raise ValueError("Outage figure requires the observed successful Docker procedure")
    start = outage["observed_signal"]["fault_start"]["elapsed_seconds"]
    firing = outage["alerts"]["firing"]["elapsed_seconds"]
    clearing = outage["alerts"]["clearing"]["elapsed_seconds"]
    recovery = outage["recovery"]["elapsed_seconds"]
    if seasonal["state_windows"] != 30:
        raise ValueError("Seasonal comparison requires the declared 30 state-windows")
    if reproduction["status"] != "passed" or reproduction["recovered_http_status"] != 200:
        raise ValueError("Outage reproduction requires a verified recovery")
    values = {
        "MainSource": MAIN_SOURCE,
        "MainCIRun": MAIN_CI_RUN,
        "MainCIPassed": "1,044",
        "MainCISkipped": 109,
        "MainCICoverage": 82,
        "OutageStart": f"{start:.2f}",
        "OutageFire": f"{firing:.2f}",
        "OutageClear": f"{clearing:.2f}",
        "OutageHttp": f"{recovery:.2f}",
        "OutageDelay": f"{firing - start:.2f}",
        "UnadjustedAlarms": seasonal["baseline_alarms"],
        "SeasonalAlarms": seasonal["seasonal_adjusted_alarms"],
        "DriftWindows": seasonal["state_windows"],
        "ReproductionDelay": f"{reproduction['fault_to_firing_seconds']:.2f}",
    }
    (output / "data-values.tex").write_text(
        "".join(f"\\newcommand{{\\{key}}}{{{value}}}\n" for key, value in values.items())
    )


TEX_ESCAPES = str.maketrans(
    {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
        "⁻": r"\textsuperscript{-}",
        "⁴": r"\textsuperscript{4}",
    }
)
EDN_INLINE = re.compile(
    r"`(?P<code>[^`]+)`|\*\*(?P<bold>[^*]+)\*\*|\*(?P<italic>[^*]+)\*"
    r"|\[(?P<label>[^\]]+)\]\((?P<target>[^\s)]+)\)"
)


def edn_inline(line: str, source_url: str) -> str:
    """Render the links and emphasis used in the decision notebook template."""
    line = " ".join(line.split())
    fragments = []
    end = 0
    for match in EDN_INLINE.finditer(line):
        fragments.append(line[end : match.start()].translate(TEX_ESCAPES))
        if code := match["code"]:
            fragments.append(rf"\nolinkurl{{{code}}}")
        elif bold := match["bold"]:
            fragments.append(rf"\textbf{{{bold.translate(TEX_ESCAPES)}}}")
        elif italic := match["italic"]:
            fragments.append(rf"\emph{{{italic.translate(TEX_ESCAPES)}}}")
        else:
            url = urljoin(source_url, match["target"])
            label = match["label"].translate(TEX_ESCAPES)
            fragments.append(rf"\href{{{url}}}{{{label}}}")
        end = match.end()
    fragments.append(line[end:].translate(TEX_ESCAPES))
    return "".join(fragments)


def write_edn_annex(output: Path, entries: list[Path]) -> None:
    """Typeset the numbered Markdown entries without maintaining a second copy."""
    lines = []
    for path in entries:
        source_url = f"{REPO_URL}/blob/{MAIN_SOURCE}/{path.relative_to(ROOT).as_posix()}"
        source = path.read_text(encoding="utf-8").strip()
        for block in re.split(r"\n[ \t]*\n+", source):
            if block.startswith(("- ", "* ")):
                items = re.split(r"\n[-*] ", block[2:])
                lines.append(r"\begin{itemize}")
                for item in items:
                    lines.append(r"\item " + edn_inline(item, source_url))
                lines.append(r"\end{itemize}")
            elif block.startswith("## "):
                lines.append(r"\needspace{3\baselineskip}")
                lines.append(r"\paragraph*{" + edn_inline(block[3:], source_url) + "}")
            elif block.startswith("# "):
                lines.append(r"\needspace{7\baselineskip}")
                lines.append(r"\subsection*{" + edn_inline(block[2:], source_url) + "}")
            else:
                lines.append(edn_inline(block, source_url))
            lines.append("")
    (output / "edn-annex.tex").write_text("\n".join(lines), encoding="utf-8")


def package_sources(output: Path, paths: list[Path]) -> Path:
    """Package editable documents, notebook entries and versioned figure inputs."""
    target = output / "endesa-delivery-sources-DRAFT.zip"
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in paths:
            member = zipfile.ZipInfo(
                path.relative_to(ROOT).as_posix(), date_time=(2026, 11, 12, 0, 0, 0)
            )
            member.compress_type = zipfile.ZIP_DEFLATED
            member.external_attr = 0o100644 << 16
            archive.writestr(member, path.read_bytes())
    return target


def build(output: Path) -> dict:
    """Build sequentially and retain logs, source identities and structural checks."""
    if not output.is_relative_to(ROOT / "temporary"):
        raise ValueError("Output must be below this source root's ignored temporary/")
    for tool in ("pdflatex", "pdfinfo", "pdftotext", "qpdf"):
        if shutil.which(tool) is None:
            raise RuntimeError(f"Required installed tool is unavailable: {tool}")
    entries = sorted((ROOT / "docs" / "edn").glob("[0-9][0-9][0-9][0-9]-*.md"))
    if len(entries) < 23 or [int(path.name[:4]) for path in entries] != list(
        range(1, len(entries) + 1)
    ):
        raise ValueError("The report requires consecutive EDN entries, starting with 001–023")
    output.mkdir(parents=True, exist_ok=True)
    write_chart_data(output)
    write_edn_annex(output, entries)
    env = os.environ.copy()
    env["TEXINPUTS"] = str(SOURCE) + os.pathsep + str(output) + os.pathsep
    env["SOURCE_DATE_EPOCH"] = "1794484800"
    env["FORCE_SOURCE_DATE"] = "1"
    checked = []
    for source_name, stem in (
        ("report.tex", "endesa-final-report-DRAFT"),
        ("presentation.tex", "endesa-final-presentation-DRAFT"),
    ):
        for attempt in (1, 2):
            with (output / f"{stem}-pass-{attempt}.txt").open("w") as handle:
                subprocess.run(
                    [
                        "pdflatex",
                        "-no-shell-escape",
                        "-interaction=nonstopmode",
                        "-halt-on-error",
                        "-jobname=" + stem,
                        str(SOURCE / source_name),
                    ],
                    cwd=output,
                    env=env,
                    stdout=handle,
                    stderr=subprocess.STDOUT,
                    timeout=120,
                    check=True,
                )
        pdf = output / (stem + ".pdf")
        final_log = (output / f"{stem}-pass-2.txt").read_text()
        if any(
            marker in final_log
            for marker in ("Overfull", "undefined references", "undefined citations")
        ):
            raise ValueError(f"Unresolved layout/reference diagnostic: {pdf.name}")
        structure = command(["qpdf", "--check", str(pdf)])
        info = command(["pdfinfo", str(pdf)])
        pages = int(re.search(r"^Pages:\s+(\d+)", info, re.MULTILINE)[1])
        body_pages = None
        if source_name == "report.tex":
            reference = re.search(
                r"^\\zref@newlabel\{main-report-end\}\{[^\n]*?\\abspage\{(\d+)\}",
                (output / f"{stem}.aux").read_text(),
                re.MULTILINE,
            )
            if reference is None:
                raise ValueError("Report is missing the page marker before its annexes")
            body_pages = int(reference[1])
            if not 1 <= body_pages <= min(pages, 30):
                raise ValueError(f"Report exceeds the 30-page limit before annexes: {body_pages}")
        elif pages != 16:
            raise ValueError(f"Unexpected page count: {pdf.name}: {pages}")
        extracted = output / (stem + ".txt")
        subprocess.run(["pdftotext", "-layout", str(pdf), str(extracted)], check=True, timeout=60)
        if "DRAFT" not in extracted.read_text():
            raise ValueError("Required draft status is missing from extracted PDF")
        checked.append(
            {
                "file": pdf.name,
                "pages": pages,
                **(
                    {"body_pages": body_pages, "annex_pages": pages - body_pages}
                    if body_pages is not None
                    else {}
                ),
                "sha256": digest(pdf),
                "qpdf": structure,
                "pdfinfo": info,
            }
        )
    source_commit = None
    dirty = None
    if (ROOT / ".git").exists():
        source_commit = command(["git", "rev-parse", "HEAD"])
        dirty = command(["git", "status", "--porcelain"]).splitlines()
    source_paths = sorted(
        {
            *SOURCE.glob("*.tex"),
            *SOURCE.glob("*.py"),
            *SOURCE.glob("*.txt"),
            *SOURCE.glob("*.md"),
            SOURCE / "gx-tas.png",
            *entries,
            *(ROOT / name for name in (*EVIDENCE, *BEHAVIOUR, *DOCUMENTS)),
        }
    )
    archive = package_sources(output, source_paths)
    manifest = {
        "status": "DRAFT",
        "implementation_source": MAIN_SOURCE,
        "implementation_ci_run": MAIN_CI_RUN,
        "document_source_commit": source_commit,
        "document_source_dirty": dirty,
        "inputs_sha256": {str(p.relative_to(ROOT)): digest(p) for p in source_paths},
        "pdfs": checked,
        "source_archive": {"file": archive.name, "sha256": digest(archive)},
        "limits": [
            "No model/data retrieval, inference, training or service execution",
            "No registry publication, deployment, submission or human approval",
            "PDF structure/page counts checked; visual review and rehearsal separate",
        ],
    }
    (output / "build-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=ROOT / "temporary" / "issue-85" / "artifacts"
    )
    arguments = parser.parse_args()
    result = build(arguments.output.resolve())
    print(
        json.dumps(
            {
                "status": result["status"],
                "pdfs": [{"file": p["file"], "pages": p["pages"]} for p in result["pdfs"]],
            },
            indent=2,
        )
    )
