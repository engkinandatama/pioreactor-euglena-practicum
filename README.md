# Pioreactor *Euglena* practicum — analysis notebooks

Guided Jupyter notebooks for the final report of the Biological Engineering practicum (master's level). Students analyse one Pioreactor run of photoautotrophic *Euglena* sp. (20–28 Nov 2026, ~191 h): they clean the optical-density data, estimate growth rates and how reliable they are, and explore light dependence, CO₂ limitation, carbon budgets, flux balance analysis and experiment design.

No programming experience is needed. Each exercise gives you a hint, a self-check and a hidden solution.

## Quick start (Google Colab, no installation)

1. Click a **Open in Colab** button in the table below. The notebook opens directly in Colab.
2. Run the first code cell: it downloads `pio_tools.py` for you.
3. Click the 📁 folder icon on the left and upload the data file `export_Euglena-BioEng_20261130013849.zip` (get it from your teaching assistant, see [`data/README.md`](data/README.md)).
4. Run the cells from top to bottom with **Shift + Enter**.
5. To keep your work, use *File → Save a copy in Drive* in Colab.

To run locally instead: `pip install -r requirements.txt`, put the data zip in `notebooks/`, and open the notebooks with Jupyter.

## How the exercises work

| Symbol | Meaning |
|---|---|
| ✏️ **FILL IN** | Replace every `___` with a value, a name or a short formula. The hint is at the end of the same line. |
| 🔍 **Check** | Run it after filling in. It shows ✅ or ❌ with a clue, never the answer. |
| 🔑 **Show solution** | Click only if you are really stuck. |
| 💭 / 🧭 **What to look for** | Interpretation questions. The guide tells you what to compare; the conclusion is yours and goes in the report. |

`NameError: name '___' is not defined` means a blank is still empty.

## Notebooks

| Notebook | Task | Open |
|---|---|---|
| `01_cleaning_the_data` | Core task 1: clean the OD data, find artefacts, check starting absorbance | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/engkinandatama/pioreactor-euglena-practicum/blob/main/notebooks/01_cleaning_the_data.ipynb) |
| `02_growth_rate_and_reliability` | Core tasks 2–3: µmax, doubling time, sensitivity to blank, window and jump correction | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/engkinandatama/pioreactor-euglena-practicum/blob/main/notebooks/02_growth_rate_and_reliability.ipynb) |
| `03_A_effect_of_light` | Exploration A: light vs dark growth, three ODE models compared with AIC | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/engkinandatama/pioreactor-euglena-practicum/blob/main/notebooks/03_A_effect_of_light.ipynb) |
| `04_B_CO2_model` | Exploration B: ODE model of CO₂-limited growth, minimum kLa | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/engkinandatama/pioreactor-euglena-practicum/blob/main/notebooks/04_B_CO2_model.ipynb) |
| `05_C_carbon_budget` | Exploration C: carbon stock in the vial, CO₂ fixation estimate | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/engkinandatama/pioreactor-euglena-practicum/blob/main/notebooks/05_C_carbon_budget.ipynb) |
| `06_D_FBA` | Exploration D: FBA with the *Synechocystis* iJN678 proxy model (COBRApy) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/engkinandatama/pioreactor-euglena-practicum/blob/main/notebooks/06_D_FBA.ipynb) |
| `07_E_signal_processing` | Exploration E: effect of filters and window width on µmax | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/engkinandatama/pioreactor-euglena-practicum/blob/main/notebooks/07_E_signal_processing.ipynb) |
| `08_F_experiment_design` | Exploration F: designing a run that can measure CO₂ uptake efficiency | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/engkinandatama/pioreactor-euglena-practicum/blob/main/notebooks/08_F_experiment_design.ipynb) |

**Start with notebook 01.** The jump times you discover there are needed in notebooks 02, 03 and 05. The other notebooks can be run in any order, so the work can be divided within the class.

## Repository layout

```
notebooks/     the 8 notebooks + pio_tools.py (helper functions and answer checks; downloaded automatically in Colab)
data/          where the Pioreactor export goes (not included, see data/README.md)
requirements.txt
CITATION.cff
```

## Citing

If you use these notebooks unchanged in your report, cite this repository under *Data and Code Availability* (see `CITATION.cff`, or use GitHub's **Cite this repository** button). If you modify the code, publish your own version (GitHub, Zenodo or figshare) and cite that instead.

The methods used in the notebooks come from: Hall et al. (2014) for model-free µmax; Zwietering et al. (1990) for the logistic comparator; Akaike (1974) for AIC; Monod (1949) and Lewis & Whitman (1924) for the CO₂ model; Sander (2015) and Stumm & Morgan (1996) for carbonate chemistry; de Morais & Costa (2007) and Chisti (2007) for CO₂ fixation; Ebrahim et al. (2013, COBRApy), Nogales et al. (2012, iJN678) and King et al. (2016, BiGG Models) for FBA. Full references are in the assignment sheet.

## Contact

Engki Nandatama — teaching assistant, BEAMS Lab, Universitas Gadjah Mada.
