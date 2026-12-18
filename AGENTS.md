# Working in this repository

@CONSTITUTION.md

**Read `CONSTITUTION.md` before anything else.** The line above imports it for Claude Code; any other agent
opens the file itself.

**Start of session:** read `notes/status.md`. It holds where the work stands, the next step, and parked items.
Keep it current — project state belongs there, not in agent-private memory.
It is gitignored: it stays on this machine and is not published.

## What this is

Code, data pipeline, and LaTeX source for the paper **"How Restrictive is U.S. Trade Policy?"** by Michael E. Waugh.
From Census HS10-by-country import values and duties it computes three monthly tariff measures — the Trade
Restrictiveness Index (TRI), the mean weighted tariff, and duties over imports — for 30 trading partners: in
aggregate, by HS2 sector, and by end use. The same series feed the live tracker at tradewartracker.com.

The repository is **public** (`github.com/tradewartracker/how-restrictive-us-trade`). A push publishes everything
tracked, the working notes under `paper/` included.

## Where things live

`README.md` states the measures and the choices behind them. `DATA-PIPELINE.md` is the monthly update step by
step, with the schema and producer of every file. `REFACTOR-PLAN.md` is the design of the pipeline and its
verification record. Read those before re-deriving anything.

- `tri/` — the package: one definition of the loader, weights, measures, tex writers, and plot helpers. Every
  convention (weight year, what a good is, the denominator, sector exclusions, policy dates) is set once, in
  `tri/config.py`.
- `scripts/` — `build_panel.py`, `build_metrics.py`, `build_paper_inputs.py`. All computation happens here.
  `check_metrics.py` compares a rebuild with the committed metrics (see "Running and verifying").
- `data/imports-hs10/` — the 33 input files (committed). `data/panel/` — intermediate (gitignored).
  `data/metrics/` — every series the paper and tracker use, with `metrics-manifest.json` (committed).
- `TRI-*.ipynb` — read `data/metrics/`, check it, and draw. They hold no analysis logic.
- `paper/` — `how-restrictive-us-tradepolicy.tex`, the generated fragments (`results*.tex`, `table*.tex`),
  `figures/`, the PDF, and working notes.
- `tests/` — formula and identity checks, and the frozen reference `tests/baseline-2026-07/`.
- Sibling repositories: `../trade-data` builds the inputs; `../TRI-tracker` is the Heroku app the tracker
  notebook writes into; `../../github/trade-war-redux-2025` holds the statutory tariff CSVs and the registry of
  policy dates.

## Hard rules

- **Inputs are frozen deliberately.** This repository downloads nothing. `data/imports-hs10/` is written only by
  `../trade-data` (its notebook 04, which checks each file against the previous vintage before writing). Do not
  re-pull the Census API, and do not run `make-imports-hs10-dataset*.ipynb`: they are retired and would overwrite
  verified files with an unverified pull. A new data vintage starts when the user asks for it.
- **The live tracker keeps its current definition** — HS10 goods, `universe` denominator — until the user says to
  switch it. `TRI-tracker-update.ipynb` stops unless the metrics match `expected_goods` / `expected_renormalize`;
  do not change those two to make it run. The notebook writes into `../TRI-tracker`, and a push there deploys
  the app.
- **Mark text added to the paper.** Put `% Claude wrote this` on its own line before a sentence or paragraph added
  to `paper/*.tex`, and `% end Claude` after it. Small word swaps do not need it. The author removes the markers.
  Inside a paragraph, leave no blank line beside a marker: in LaTeX a blank line starts a new paragraph.
- **The dash in the paper is ` | `, not `---`.** That is the author's choice. Under the paper's default font
  encoding (OT1) the pipe prints as an em-dash. Write ` | ` in new text, leave the existing ones alone, and do
  not add `\usepackage[T1]{fontenc}`, which would print every one of them as a vertical bar.
- **Do not commit or push unless asked.** When asked to commit, add files by name, not `git add -A`.

## Running and verifying

- Run from the repository root; every path is relative to it.
- The pipeline, in order: `python scripts/build_panel.py` → `python scripts/build_metrics.py` →
  `python -m pytest tests -q` → `python scripts/build_paper_inputs.py --target YYYY-MM` → the four plotting
  notebooks → `latexmk -pdf -f how-restrictive-us-tradepolicy.tex` in `paper/`. Each stage runs in under a
  minute. `DATA-PIPELINE.md` has the full checklist.
- Notebooks run headless: `python -m jupyter nbconvert --to notebook --execute --inplace <notebook>`.
  `target_date` in the config cell sets the month; a check cell stops the notebook if `data/metrics/` is at a
  different month or was built with different weights.
- **Back up a notebook before editing it** if it has verified outputs. `CONSTITUTION.md` §4.
- **Verification here means numerical reproduction against a stored reference.** `python -m pytest tests -q`
  checks the first of two references, `python scripts/check_metrics.py` the second:
  - `tests/baseline-2026-07/` — the last outputs of the old notebook pipeline. `tests/test_reproduce.py` rebuilds
    them under the old definition (January weights, HS10 goods, `universe` denominator) to 1e-12, and the four
    `.tex` fragments line for line.
  - The committed `data/metrics/` — the current definition. `scripts/check_metrics.py` rebuilds the metrics in
    a temporary folder, under the definition the committed manifest records, and compares each file with the
    committed copy by value. `--ref <commit>` compares with an earlier commit instead, under that commit's
    definition. A change that should not move numbers must come back "identical". A change that should move
    them is reported as a before-and-after table. The generated `.tex` fragments are text, so `git diff` shows
    what moved in them.
- `data/metrics/`, the generated `.tex` fragments, and `paper/figures/` are outputs. To change a number, change
  `tri/` and rebuild; do not edit the output. `CONSTITUTION.md` §8.

### Known landmines

- **A TRI of exactly zero everywhere is the numexpr incident, not data.** One build returned an all-zero
  squared-tariff sum with numexpr and bottleneck active. `tri/__init__.py` turns both off and `tri/metrics.py`
  uses numpy arithmetic; leave those in place. `REFACTOR-PLAN.md` §6.2.
- **Three definitions are in play.** The paper: annual 2024 weights, HS8 goods, `present` denominator (the
  defaults). The live tracker: HS10 goods, `universe` denominator. The reproduction test: January weights, HS10
  goods, `universe`. `data/metrics/metrics-manifest.json` records which one `data/metrics/` carries. As
  committed it carries the paper's, so the tracker notebook stops on it.
- **A zero-import row is an absent good.** Census keeps a zero row for a good for the rest of the year. Coverage
  and the `present` denominator depend on not counting those rows as present.
- **Bloc and total files overlap the countries.** `0003` (EU), `0020` (USMCA), and `TOTAL` in
  `data/imports-hs10/` are never summed with the country files.
- **A uniform shift across countries or months is a scope error, not a revision.** Revisions are month-specific
  and change sign. `DATA-PIPELINE.md`, "Sanity checks".
- **Two "All Countries" numbers.** The country table's row is the top-20 aggregate; the prose macros are the
  30-country aggregate.
- **Some numbers in the paper are typed by hand** and do not move with the macros. Check them at every data
  refresh: "above 40 percent" for metals (abstract and introduction); "about 75 percent ... 1 percent or less"
  for the comparison month; the statutory footnote (11.5 percent, October 2026, and the difference it quotes);
  the four countries named after the country table; the title-page date. The two fixed months in `panel_months`
  (`TRI-all-country.ipynb`) are typed by hand too.
- **`latexmk` reports two bibtex errors** from uncited entries. They are expected; `-f` builds through them.
