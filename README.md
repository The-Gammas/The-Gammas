<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/figures/banner-dark.svg">
    <img src="docs/figures/banner-light.svg" width="100%" alt="The Gammas: does the change in brain connectivity under memory load predict how well a person will perform?">
  </picture>
</h1>

<p align="center">
  <a href="docs/final-report.md"><b>Final report</b></a> ·
  <a href="manuscript/slides/The%20Gammas%20-%20NMA%20project.pdf"><b>Slides</b></a> ·
  <a href="pipeline/02_canonical_analysis_and_slides.ipynb"><b>Canonical notebook</b></a> ·
  <a href="docs/data-dictionary.md"><b>Data dictionary</b></a> ·
  <a href="#reproduce-it"><b>Reproduce it</b></a>
</p>

<p align="center">
  <a href="https://github.com/The-Gammas/The-Gammas/actions/workflows/ci.yml"><img src="https://github.com/The-Gammas/The-Gammas/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI status"></a>
  <img src="https://img.shields.io/badge/python-3.12-3776AB" alt="Python 3.12">
  <a href="#licence-and-citation"><img src="https://img.shields.io/badge/license-MIT_%2B_CC_BY_4.0-526071" alt="Licence: MIT and CC BY 4.0"></a>
</p>

People did an easy memory task (0-back) and a harder one (2-back) in an MRI scanner. For each person we
measured how the coupling between 12 brain networks changed from one to the other, then asked whether that
change predicts the performance of **people the model never saw**.

## Results

| r = 0.366 | r = 0.398 | r = 0.600 |
|:---:|:---:|:---:|
| **The pattern predicts** | **It transfers** | **A simpler signal predicts better** |
| Connectivity change, 336 people, cross-validated | Trained on 301 people, tested on 100 others (95% CI 0.25 to 0.53) | Regional activation, same 336 people |

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/results-dark.svg">
  <img src="docs/figures/results-light.svg" width="100%" alt="Cross-validated correlation with 2-back accuracy. Connectivity: 0-back 0.27, reconfiguration 0.37, both 0.33. Regional activation: contrast 0.60, 0-back alone 0.57, 2-back alone 0.57.">
</picture>
</p>

Because activation does better, the predictive signal may not be specific to connectivity. That question stays
open.

We made two predictions. The **pattern** one held. The **direction** one was refined: network segregation
does fall under load as a group effect (Δ = −0.0236, p = 3.45e-05), but a larger fall does not go with better
performance (r = −0.105, p = 0.054).

> [!IMPORTANT]
> **Four limits travel with these numbers.**
> - The transfer is not an external validation: both cohorts come from the same HCP study.
> - HCP includes siblings, and family structure is not modelled.
> - Controlling for 0-back accuracy nearly halves the correlation (0.405 to 0.219 in the same partition), so
>   part of it is general ability.
> - The activation comparison is post hoc, uses more features (360 against 78) and does not control vascular
>   reactivity.

Every value with its protocol, sample and source cell is in the [final report](docs/final-report.md), which
overrides any other file here.

## How it works

```mermaid
flowchart LR
    A["<b>fMRI</b><br/>0-back and 2-back<br/>360 regions"] --> B["<b>Connectivity</b><br/>one matrix<br/>per condition"]
    B --> C["<b>Fingerprint</b><br/>12 within networks<br/>+ 66 between = 78"]
    C --> D["<b>Change</b><br/>2-back − 0-back"]
    D --> E["<b>Ridge model</b><br/>trained on<br/>one group"]
    E --> F["<b>Cross-validation</b><br/>336 people"]
    E --> G["<b>Transfer test</b><br/>301 → 100 people"]
```

One preprocessing choice carries much of the effect: conditions are shifted by **4 s** to follow the blood
response. Without that shift the same code gives r = 0.152. It is the package default, and a test protects it.

## Reproduce it

**Check the code. No data needed.**

```bash
git clone https://github.com/The-Gammas/The-Gammas.git && cd The-Gammas
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
make test
```

**Re-run the analysis.** Accept the HCP terms and place the data as [`data/README.md`](data/README.md)
describes (about 9 GB), then:

```bash
make reproduce   # about 8 minutes
```

The canonical notebook stops by itself if it no longer reproduces r = 0.366.

<details>
<summary><b>Use the data layer in your own notebook, or in Colab</b></summary>
<br>

```python
import sys
from pathlib import Path

ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / "gammas").is_dir())
sys.path.insert(0, str(ROOT))
from gammas import datasets as ds, preprocessing as pp, evaluation as ev

spec = ds.spec_b(ROOT / "data")                              # primary cohort; spec_a is the transfer cohort
bold = pp.condition_timeseries(spec, ds.load_subjects(spec)[0], "2back")   # (360 regions, 312 frames)
```

In Colab, the setup cell of each notebook clones the code and installs the requirements. It does not bring
the HCP data (about 1 GB for cohort A, 8 GB for B).

</details>

## Explore the repository

| If you want to… | Open |
|---|---|
| Understand the project from start to finish | [`docs/final-report.md`](docs/final-report.md) |
| See how each figure and number should be read | [Presenter guide](manuscript/slides/presenter_guide_w3d5.md) |
| Look at the data before modelling | [`pipeline/01`](pipeline/01_explore_dataset_b.ipynb) |
| Follow every number to its code | [`pipeline/02`](pipeline/02_canonical_analysis_and_slides.ipynb) |
| Know why we did not adopt a stronger-looking method | [`pipeline/03`](pipeline/03_method_benchmark_tangent_fc.ipynb) |
| Compare the submitted numbers with the final ones | [`pipeline/04`](pipeline/04_goutham_pipeline_reconciliation.ipynb) |
| Read the submitted abstract | [`manuscript/abstract.md`](manuscript/abstract.md) |
| Contribute | [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`AGENTS.md`](AGENTS.md) for coding agents |

<details>
<summary><b>Folder map</b></summary>
<br>

| Folder | What it holds |
|---|---|
| [`gammas/`](gammas/) | Shared Python package: data loading, preprocessing, connectivity, evaluation |
| [`tests/`](tests/) | Tests for the package and for the repository itself |
| [`pipeline/`](pipeline/README.md) | Notebooks reviewed by the group |
| [`docs/`](docs/) | Final report, data dictionary, meeting minutes and the [frozen archive](docs/archive/README.md) |
| [`manuscript/`](manuscript/README.md) | Abstract, references, literature review and slides |
| [`sandbox/`](sandbox/) | One folder per member; the dated record of how the analysis was reached |
| [`data/`](data/README.md) | Local HCP data, never committed |

</details>

## Team

**Valeria Moraga · Kerem Akyurt · Goutham Arcod · Jaime Alonso Pineda Moreno · Arefeh Lali Dehaghi**

With Pratik Bhandari as a pod member (not an author, by recorded decision), pod TA Andrea Buccellato and
project TA Azman Akhter. Neuromatch Academy 2026, pod Ifrit Ras el Hanout, Group 1. The project closed on
24 July 2026.

Commit counts do not reflect who did what: several members worked through shared documents, slides and
meetings. Roles and the evidence for each are in [`AUTHORS.md`](AUTHORS.md).

## Licence and citation

Code is under [MIT](LICENSE); text and figures are under [CC BY 4.0](LICENSE-DOCS.md). To cite this work, use
**Cite this repository** in the sidebar or [`CITATION.cff`](CITATION.cff).

The data belong to the Human Connectome Project and are not included. Anyone using them must accept the
[HCP Data Use Terms](https://www.humanconnectome.org/study/hcp-young-adult/document/wu-minn-hcp-consortium-open-access-data-use-terms).
We keep the [NMA Code of Conduct](https://docs.neuromatch.io/p/vIfHFwWpiwsIOa/Code-of-Conduct).
