<div align="center">

# 🧠 The Gammas

### Does functional-connectivity reconfiguration under working-memory load predict individual performance?

HCP N-back · Neuromatch Academy CompNeuro 2026 · Pod Ifrit Ras el Hanout · Group 1

[![Project closed 24 Jul 2026](https://img.shields.io/badge/project-closed_24_Jul_2026-455a64)](docs/final-report.md)
[![Dataset HCP N-back](https://img.shields.io/badge/dataset-HCP_N--back_(A%2FB)-c62828)](data/README.md)
[![Atlas Glasser 360](https://img.shields.io/badge/atlas-Glasser_360_·_Cole--Anticevic-00897b)](docs/data-dictionary.md)
[![CI](https://github.com/The-Gammas/The-Gammas/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/The-Gammas/The-Gammas/actions/workflows/ci.yml)
[![License MIT + CC BY 4.0](https://img.shields.io/badge/license-MIT_·_CC--BY--4.0-1e88e5)](LICENSE)

</div>

## What we found

We compared each person's brain connectivity during an easy memory task (0-back) and a harder one
(2-back), and asked whether that change predicts how well *other, unseen* people perform.

- **The pattern predicts.** The 78-feature reconfiguration fingerprint (2-back − 0-back FC, 12
  Cole-Anticevic networks) predicts 2-back accuracy in held-out participants: repeated-CV
  **r = +0.366 ± 0.024** (n = 336).
- **It transfers.** Trained on 301 participants and tested on 100 others from the same HCP study, it
  reaches **r = +0.398** (bootstrap 95% CI [+0.25, +0.53]).
- **The direction was refined, not confirmed.** Network segregation drops under load as a group effect
  (Δ = −0.0236, p = 3.45e-05), but a larger drop does not predict better performance (r = −0.105,
  p = 0.054).
- **A simpler signal predicts more strongly.** Regional activation reaches r = 0.600, and 0-back
  activation alone 0.571. Whether the signal is *specific to connectivity* stays open.

![Cross-validated correlation with 2-back accuracy for six feature sets: 0-back FC 0.27, FC reconfiguration 0.37, both combined 0.33, activation contrast 0.60, 0-back activation 0.57 and 2-back activation 0.57.](docs/figures/results-summary.png)

*Blue, functional connectivity; orange, regional activation. The comparison is post hoc and not matched
for number of features. Drawn from the stored output of `pipeline/02` by
[`make_results_summary.py`](docs/figures/make_results_summary.py).*

**Read these numbers with four limits in mind.** Both cohorts come from the same HCP study, so the
transfer is not an external validation. HCP includes siblings and family structure is not modelled. The
correlation nearly halves once 0-back accuracy is controlled (0.405 to 0.219 in the same partition), so
part of it is general ability. Vascular reactivity is uncontrolled in the activation comparison. Details:
[final report §7](docs/final-report.md).

> **📕 [`docs/final-report.md`](docs/final-report.md) is the source of truth.** Any number quoted
> elsewhere without a protocol, an `n` and a source cell is superseded by it; everything dated before
> 24 Jul 2026 records what was known then.

## Start here

1. **[`docs/final-report.md`](docs/final-report.md)** — question, data, method, canonical results table, limitations, open threads.
2. **[The presented deck](manuscript/slides/The%20Gammas%20-%20NMA%20project.pdf)** (11 slides, as delivered 24 July 2026) with [`presenter_guide_w3d5.md`](manuscript/slides/presenter_guide_w3d5.md) — how each figure and number is meant to be read.
3. **[`docs/data-dictionary.md`](docs/data-dictionary.md)** — the single authority on files, variables and the two cohorts.

Then, depending on why you came:

| I want to… | Go to |
|---|---|
| **Re-run the analysis** | [`data/README.md`](data/README.md) for the data (~9 GB), then `make reproduce` (~8 min) |
| **Reuse the code** | [`gammas/`](gammas/) and [`tests/`](tests/) · `make test` runs in under a second |
| **Read the submitted abstract** | [`manuscript/abstract.md`](manuscript/abstract.md) |
| **Contribute** | [CONTRIBUTING.md](CONTRIBUTING.md) (where things go, branches, tests) · [AGENTS.md](AGENTS.md) (agent contract) |

## Evidence map

Every number and figure on the slides comes from
[`pipeline/02_canonical_analysis_and_slides.ipynb`](pipeline/02_canonical_analysis_and_slides.ipynb),
which runs top to bottom and self-checks against the canonical `r = 0.366` at cell 10. The executed
sandbox notebooks below stay as the dated source record, so the chronology remains auditable.

| Result | Number | Where |
|---|---|---|
| Reconfiguration predicts WM | r ≈ 0.366 repeated CV; permutation p < 0.001 for the seed-42 partition (r = 0.405) | source [`sandbox/jaime/04`](sandbox/jaime/04_goutham_pipeline_on_B.ipynb) |
| Identity-disjoint B→A transfer *(same HCP study, not an external cohort)* | r ≈ 0.398 | source [`sandbox/jaime/05`](sandbox/jaime/05_dataset_A_external_validation.ipynb) |
| **The result that changed the conclusion:** activation predicts more strongly; reconfiguration adds nothing clear over 0-back FC | 0.600 vs 0.366 | source [`sandbox/jaime/08`](sandbox/jaime/08_activation_vs_reconfiguration.ipynb) |
| Tangent-space representation evaluated | **POSTPONE ADOPTION** | [`pipeline/03`](pipeline/03_method_benchmark_tangent_fc.ipynb) |
| Goutham's pipeline reconciled + brain maps | fingerprint 0.366; ΔSeg −0.024, not −0.048 | [`pipeline/04`](pipeline/04_goutham_pipeline_reconciliation.ipynb) |

## How the repo is organised

```text
gammas/        shared A/B data layer: datasets → preprocessing → connectivity → evaluation
tests/         tests for the layer and for the repo itself (links, notebook outputs), no data required
pipeline/      group-reviewed notebooks: EDA, canonical evidence, two benchmarks
docs/          final report, data dictionary, README figure, meeting minutes, frozen archive/
manuscript/    abstract, references, proposal, literature review, writing guide, the presented deck
sandbox/       per-person exploration, one folder per member — the audit trail
data/          local HCP data — gitignored except its README, never committed
```

Area indexes: [`pipeline/`](pipeline/README.md) · [`manuscript/`](manuscript/README.md) ·
[`data/`](data/README.md) · [`sandbox/jaime/`](sandbox/jaime/README.md) · which file is authoritative
for which fact: [final report §9](docs/final-report.md)

*Rule of thumb: if a teammate would read it to **know what happened** it goes in `docs/`; if they would
reuse it to **write a paper**, `manuscript/`.*

## Team

Valeria Moraga · Kerem Akyurt · Goutham Arcod · Jaime Alonso Pineda Moreno · Arefeh Lali Dehaghi,
with Pratik Bhandari as a pod member and, by recorded decision, not an author.

Author order, CRediT roles and the evidence behind each are in [AUTHORS.md](AUTHORS.md) — read it
before reading anything into the commit history: several members delivered through shared documents,
slides and meetings. Methods contributed by a teammate stay under their name in
[`gammas/contributed.py`](gammas/contributed.py).

<details>
<summary><b>⚙️ Setup</b></summary>

**Google Colab.** A notebook's setup cell clones the repo and installs requirements — that brings the
*code*, not the HCP data (~1 GB for A, ~8 GB for B): fetch that per [`data/README.md`](data/README.md).

**Local** (Python 3.12; CI tests the newest library versions and the oldest ones `requirements.txt` allows):

```bash
git clone https://github.com/The-Gammas/The-Gammas.git
cd The-Gammas
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
make test                                            # sanity check, no data needed
```

Notebooks at any depth import the shared layer the same way — it locates the package rather than
guessing a relative hop:

```python
ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / "gammas").is_dir())
sys.path.insert(0, str(ROOT))
from gammas import datasets as ds, preprocessing as pp, evaluation as ev
```

</details>

## Data use and licence

The NMA subset derives from the **Human Connectome Project**; every user must follow the
[HCP Data Use Terms](https://www.humanconnectome.org/study/hcp-young-adult/document/wu-minn-hcp-consortium-open-access-data-use-terms).
Raw data and subject-level derived files are **not** versioned here — see
[`data/README.md`](data/README.md) to obtain and place them.

Code under the **MIT License** ([LICENSE](LICENSE)), text and figures under **CC BY 4.0**
([LICENSE-DOCS.md](LICENSE-DOCS.md)). If you reuse
this work, cite it with [CITATION.cff](CITATION.cff) and credit the authors in [AUTHORS.md](AUTHORS.md).
Conduct: we keep the [NMA Code of Conduct](https://docs.neuromatch.io/p/vIfHFwWpiwsIOa/Code-of-Conduct).
