"""Regression checks for the delivery editions and evidence pins."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build


class BuildTests(unittest.TestCase):
    def setUp(self):
        temporary = build.ROOT / "temporary"
        temporary.mkdir(exist_ok=True)
        directory = TemporaryDirectory(dir=temporary)
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.enterContext(patch.object(build, "ROOT", self.root))

    def git(self, *args):
        return build.command(
            [
                "git",
                "-c",
                "user.name=Delivery test",
                "-c",
                "user.email=delivery-test@example.invalid",
                "-c",
                "commit.gpgsign=false",
                *args,
            ],
            cwd=self.root,
        )

    def write_notebook(self, count):
        directory = self.root / "docs" / "edn"
        directory.mkdir(parents=True, exist_ok=True)
        rows = []
        for number in range(1, count + 1):
            name = f"{number:04d}-entry.md"
            title = f"EDN-{number:03d}: Fixture entry"
            status = "Proposed for discussion" if number > 23 else "Reviewed"
            (directory / name).write_text(f"# {title}\n\n## Rationale\n\nFixture.\n")
            rows.append(f"| [{title}]({name}) | 2026-12-01 | M6 | {status} |")
        (directory / "README.md").write_text("\n".join(rows) + "\n")
        return directory

    def test_draft_requires_a_cover_marker(self):
        cover = "Forecasting electricity demand\fThis annex contains the 23 numbered entries."
        with self.assertRaisesRegex(ValueError, "draft status"):
            build.check_pdf_text("report.tex", cover, "", final=False, edn_count=23)
        build.check_pdf_text("report.tex", "DRAFT " + cover, "", final=False, edn_count=23)

    def test_final_rejects_draft_markers_and_checks_the_annex_count(self):
        text = "Forecasting electricity demand\fThis annex contains the 23 numbered entries."
        build.check_pdf_text(
            "report.tex", text + " The draft turned into a workflow.", "", final=True, edn_count=23
        )
        with self.assertRaisesRegex(ValueError, "Draft marking"):
            build.check_pdf_text("report.tex", text + " DRAFT", "", final=True, edn_count=23)
        with self.assertRaisesRegex(ValueError, "Draft marking"):
            build.check_pdf_text(
                "report.tex", text, "Subject: Final report draft", final=True, edn_count=23
            )
        with self.assertRaisesRegex(ValueError, "annex count"):
            build.check_pdf_text("report.tex", text, "", final=True, edn_count=25)

    def test_ci_record_requires_a_successful_main_push(self):
        path = self.root / build.CI_EVIDENCE
        path.parent.mkdir(parents=True)
        run = {
            "id": 123,
            "run_attempt": 2,
            "head_sha": "f" * 40,
            "head_branch": "main",
            "event": "pull_request",
            "conclusion": "success",
            "created_at": "2026-12-01T10:00:00Z",
            "passed": 10,
            "skipped": 0,
            "coverage": 90,
        }
        path.write_text(json.dumps(run))
        with self.assertRaisesRegex(ValueError, "successful main CI run"):
            build.read_ci_evidence()
        run["event"] = "push"
        path.write_text(json.dumps(run))
        self.assertEqual(build.read_ci_evidence(), run)

    def test_checkout_and_fetched_main_match_the_ci_code(self):
        self.git("init", "--quiet", "--template=")
        implementation = self.root / "implementation.py"
        implementation.write_text("value = 1\n")
        self.git("add", "implementation.py")
        self.git("commit", "--quiet", "-m", "Record CI revision")
        source = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/main", source)

        guide = self.root / "docs" / "guide.md"
        guide.parent.mkdir()
        guide.write_text("Report revision\n")
        self.git("add", "docs")
        build.check_implementation_pin(source)
        implementation.write_text("value = 2\n")
        with self.assertRaisesRegex(ValueError, "checkout differs"):
            build.check_implementation_pin(source)
        self.git("add", "implementation.py")
        self.git("commit", "--quiet", "-m", "Change implementation")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "--quiet", "--detach", source)
        with self.assertRaisesRegex(ValueError, "fetched origin/main differs"):
            build.check_implementation_pin(source)

    def test_annex_omits_untracked_files(self):
        self.git("init", "--quiet", "--template=")
        directory = self.write_notebook(23)
        self.git("add", "docs/edn")
        (directory / "0024-untracked.md").write_text("# Held proposal\n")
        entries, proposals = build.read_edn_entries()
        self.assertEqual(len(entries), 23)
        self.assertFalse(proposals)

    def test_annex_labels_indexed_proposals_in_an_offline_archive(self):
        directory = self.write_notebook(25)
        entries, proposals = build.read_edn_entries()
        self.assertEqual(len(entries), 25)
        self.assertEqual(proposals, {directory / "0024-entry.md", directory / "0025-entry.md"})
        build.write_edn_annex(self.root, entries, proposals, "f" * 40)
        annex = (self.root / "edn-annex.tex").read_text()
        self.assertEqual(annex.count("Proposal pending team agreement."), 2)


if __name__ == "__main__":
    unittest.main()
