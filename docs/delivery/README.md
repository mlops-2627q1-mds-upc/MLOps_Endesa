# Final report and presentation sources

These sources build the report and a static presentation for #85. The
[delivery ledger](../final-delivery.md) records the reviewed implementation and
the release checks. The report includes a bibliography and an annex built from
the numbered entries in the notebook index. Entries marked as proposals in the
index carry a label that team agreement is pending.

## Which files go to Atenea?

For the 24-slide talk, pair the report with a PDF of the same Slidev deck.
Build both from the same Git commit.

| File to submit | Build output |
| --- | --- |
| [`MLOps_Endesa_Final_Report.pdf`](MLOps_Endesa_Final_Report.pdf) | `temporary/issue-85/artifacts-final/endesa-final-report.pdf` |
| `MLOps_Endesa_Final_Presentation.pdf` | `docs/delivery/slidev/Endesa-forecast-service.pdf` |

Use the [Slidev export instructions](slidev/README.md#export-and-verify) for
the interactive talk, its PDF and the presenter notes. The report builder
also produces a separate 16-slide Beamer version. The report source ZIP
rebuilds that version. To archive the editable 24-slide deck separately,
run this from the repository root at the reviewed commit.

```sh
git archive --format=zip -o temporary/MLOps_Endesa_Slidev_Source.zip HEAD docs/delivery/slidev
```

## Build the report and Beamer version

The report uses pdfLaTeX. The 16:9 presentation uses Beamer with editable TikZ and
pgfplots figures. This reuses the installed TeX workflow and needs no model,
dataset, browser, service, network access or new Python dependencies. The PDF
presentation is static. Its [source](presentation.tex) and
[speaker guide](speaker-guide.txt) are editable. We have allocated 15 minutes
and still need to time a rehearsal.

Run the draft build from the repository root with Python 3.11+, pdfLaTeX,
Poppler (`pdfinfo`, `pdftotext`) and qpdf. The report uses the TeX Live
packages `libertinus`, `libertinus-type1`, `fontaxes`, `sourcesanspro`,
`inconsolata` and `titlesec` alongside TikZ and pgfplots.

```sh
python3 docs/delivery/build.py
```

For final review, run the build with `--final`. The PDFs and source ZIP omit
the `-DRAFT` suffix, and the PDFs omit draft labels on pages and in metadata.
The report contains the five team members’ final contribution agreement. See the [delivery ledger](../final-delivery.md) for the other
submission checks.

```sh
python3 docs/delivery/build.py --final
```

The draft build writes to `temporary/issue-85/artifacts` and the final build
writes to `temporary/issue-85/artifacts-final`. Use `--output` to choose another
directory under `temporary/`.

After editing the report, review the final build and update the PDF linked
above in the same commit as the source. With the default output directory,
run these commands from the repository root.

```sh
cp temporary/issue-85/artifacts-final/endesa-final-report.pdf docs/delivery/MLOps_Endesa_Final_Report.pdf
git add docs/delivery/MLOps_Endesa_Final_Report.pdf
```

After committing, rebuild with `--final` on the same TeX installation and
compare the tracked copy with the fresh build. `cmp` exits silently when
the files match.

```sh
python3 docs/delivery/build.py --final
cmp docs/delivery/MLOps_Endesa_Final_Report.pdf temporary/issue-85/artifacts-final/endesa-final-report.pdf
```

The builder compares errors from the two minimum-functionality reports
on the same synthetic series. The monitoring JSON supplies the interval
counts, coverage, serving times and outage timeline. The builder writes
the chart inputs and the EDN annex to the output directory and compiles
each PDF twice.

The UPC and FIB marks on the cover come from page 1 of the faculty's
[Manual del sistema de gestió documental](https://www.fib.upc.edu/sites/fib/files/documents/fib/qualitat-manual_del_sistema_de_gestio_documental.pdf).
The source archive includes the image extracted from that page as
[`upc-fib.png`](upc-fib.png). LaTeX places each mark separately.

The report includes a crop of the raw TAS validation page (`gx-tas.png`).
On 11 December 2026 the report revision used a local copy of the archive
with the pinned SHA-256. The parser and split code produced the raw directory
hash and four processed hashes in `data/raw.dvc` and `dvc.lock`. The GX and
Python checks passed. To inspect equivalent results with authorised data access,
follow Annex C and select the raw TAS validation in Data Docs. The screenshot
contains the four GX checks on this table. It omits the surrounding navigation
and contains no underlying demand series.

The [CI record](implementation-ci.json) supplies the revision, run attempt and
test counts for both PDFs. In a Git checkout, the final build compares tracked
files outside the documentation with that revision, including the locally fetched
`origin/main` when available. Refresh that ref before preparing a hand-in. When
implementation changes, update the record from a successful CI run on `main`
and review the surrounding claims and links. Archived document sources use
their bundled CI record and rebuild without Git or network access.

Each build writes both PDFs, the source ZIP, `build-manifest.json` and TeX
logs. Use a separate output directory to keep a prior build.

The ZIP contains editable delivery sources, versioned figure inputs, the EDN
entries, the [Virtech rehearsal](../evidence/virtech-2026-12-12.md),
the [published-image tests](../evidence/virtech-release-2026-12-12.md),
the Alertmanager configuration, delivery runbooks, cards and requirements.
For DVC retrieval, use Annex C. Specify the remote with `-r origin` and use the
`split` stage to restore all four Parquet files.

Extract the ZIP into an empty folder and rerun the same build command, including `--final` for the
final edition. Use `git archive <reviewed-sha>` for the separate software
snapshot.

The builder checks PDF structure, cover text, draft status and the EDN count.
It uses the LaTeX page marker to check the 30-page report limit before the
annexes and checks that the presentation has 16 slides. Run the builder tests
with `python3 -m unittest discover -s docs/delivery`.

Render the final PDFs for visual inspection.

```sh
mkdir -p temporary/issue-85/qa/report temporary/issue-85/qa/slides
pdftoppm -r 110 -png temporary/issue-85/artifacts-final/endesa-final-report.pdf \
  temporary/issue-85/qa/report/page
pdftoppm -r 120 -png temporary/issue-85/artifacts-final/endesa-final-presentation.pdf \
  temporary/issue-85/qa/slides/slide
```

Open every rendered page, check diagrams and table labels at readable size, then
rehearse using the guide. Track the reviewed report PDF alongside its source.
Keep intermediate builds, bundles and rendered pages under ignored `temporary/`.

## Architecture diagrams in the report

Pau Adal drew the original component, deployment and sequence diagrams.
The three M4 figures adapt the team’s [reviewed PlantUML versions](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/tree/d6ca5d6a14f0bc6d3379fdde279eda79d350bfe8/docs/architecture)
in [PR #108](https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/pull/108).
The [revised deployment view](../architecture/deployment-view.puml) shows
the two private builds and the checks that remain for monitoring. Each caption
links to its source. The print versions are editable TikZ so
the report builds offline with the same command.

| Reviewed view | Print source | What to check when updating |
| --- | --- | --- |
| Components | [report-architecture.tex](report-architecture.tex) | The quality exporter reads forecast scores. Demand drift uses the available observations separately. |
| Deployment | [physical.tex](physical.tex) | Distinguish the two published images from the separate monitoring rehearsal. |
| Forecast request | [forecast-sequence.tex](forecast-sequence.tex) | Check the HTTP responses in the API and the local Prometheus interval. |

The slides still use their own summary in [architecture.tex](architecture.tex).
