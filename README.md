# Safety nets for risky cooperation: an agent-based model inspired by Kawésqar whaling

This repository contains the model, scripts and notebooks needed to reproduce the results of:

> Briz i Godino, I., Santos, J. I., Ahedo, V., Álvarez, M. R., & Galán, J. M. (2026).
> *Safety nets for risky cooperation: An agent-based model inspired by Kawésqar whaling.*
> Journal of Artificial Societies and Social Simulation **X**(Y): ZZ. [PDF](https://…)

The article is the revised version of the manuscript originally submitted as *Is it worth the risk? A quantitative
exploration of cooperative whale hunting among the Kawésqar hunter-fisher-gatherer society*. The code of that
submission is release **v1.0.1** (commit `b1304a2`); this version keeps it unchanged and adds the model variants,
experiments and analyses of the revised article.


## 🧠 Summary

The model is a stylized agent-based model of risky cooperation, implemented in NetLogo. In each tick, every agent
decides whether to join a collective hunt, whose success depends on how many unharmed agents take part and in which
each participant may be harmed, and whether to put its resources into a pool shared among helpers and hunters.
Behaviour spreads by payoff-biased imitation of a fitness that combines material resources and a social payoff,
weighted by a parameter θ. The stationary behaviour of the process is explored with a Latin hypercube design,
interpretable surrogate models (random forest and explainable boosting machine), direct sweeps over θ and the
probability of harm, and variants that remove redistribution or change the structure of the social payoffs.

The simulation outputs are not included (the original runs were not either); every output used in the article can
be regenerated with the model and the fixed random seeds stored in it.


## 📁 Repository structure

```
.
├── LICENSE                                   # MIT License (the NetLogo models are GPL-3.0, see below)
├── CITATION.cff
├── environment.yml                           # Conda environment
├── model/
│   ├── kawesqar_v01.nlogo                    # Published model (release v1.0.1; Latin hypercube runs)
│   ├── kawesqar_v01-experiment-template.xml  # BehaviorSpace template of the Latin hypercube runs
│   └── kawesqar_v02.nlogo                    # Single model for every experiment of the revised article
├── notebooks/
│   ├── kawesqar_coop.ipynb                   # Plots of some of the model's functions
│   ├── lhsampling.ipynb                      # Latin hypercube design and scripts for the computing cluster
│   ├── lhs_analysis_exploration.ipynb        # Exploratory analysis and stationarity tests (Appendix C.1)
│   ├── lhs_analysis_clustering.ipynb         # Clustering of the original submission (kept for reference)
│   ├── lhs_analysis_clustering_behaviour.ipynb  # Behavioural regimes of the revised article (Fig. 4, App. B)
│   └── lhs_analysis_interpretation.ipynb     # Random forest and EBM surrogate models
├── scripts/
│   ├── paths.py                              # Locations of model, results and figures; experiment names
│   ├── run_behaviorspace.py                  # Runs the BehaviorSpace experiments of kawesqar_v02.nlogo headless
│   ├── analysis/
│   │   ├── reported_values.py                # Recomputes the values quoted in the text of the article
│   │   ├── paths_to_regimes.py               # Appendix C.2 and Table C1
│   │   ├── uniform_compression.py            # Appendix F (uniform compression of social payoffs)
│   │   └── egalitarian.py                    # Appendix F (egalitarian specification)
│   └── figures/                              # One script per figure of the revised article (see below)
├── figures/
│   ├── (figures of the original submission)
│   └── revision/                             # Figures of the revised article (SVG and PNG)
└── doc/
    ├── experiments.md                        # Experiments of the article: settings, seeds, outputs, scripts
    └── model_v02_verification.md             # Verification that kawesqar_v02.nlogo reproduces its sources
```


## 🧩 Model versions

* `model/kawesqar_v01.nlogo` is the published model (release v1.0.1). The Latin hypercube runs (1,000 parameter
  combinations × 30 replicates × 50,000 ticks) were made with it.
* `model/kawesqar_v02.nlogo` is a single model for those runs and for every additional experiment of the revised
  article (Appendix B, Table B1). It adds switches for the variants and does not change any computation: **with its
  default values it is the published model**, with the same random-number stream and the same results for the same
  seed. The changes are marked `;; v02` in the code, and its Info tab describes the controls:

  | Control | Default | Effect |
  |---|---|---|
  | `safety-net?` | on | off: no pool; helpers keep their resources (model without redistribution) |
  | `hunt-social-premium?` | on | off: the social payoff depends only on helping |
  | `social-gap` (d) | 0.3 | mean social payoffs 0.5 + d, 0.5 and 0.5 − d (uniform compression) |
  | `egalitarian?` | off | on: social payoff 0.5 + p (hunts and shares), 0.5 (shares), 0.5 − s (does not share) |
  | `hunt-premium` (p), `sharing-sanction` (s) | 0, 0.3 | parameters of the egalitarian specification |
  | `initial-population` | "random" | "all-hunt-and-help" or "none-hunt-or-help" (Appendix C.2) |
  | `fitness-form` | "cobb-douglas" | "additive" (not used in the article) |

  Every experiment of the article is stored in the model as a BehaviorSpace experiment named after its entry in
  `doc/experiments.md` (for example `EXP-012_direct-sweep_net-on-off`), with its random seeds
  (`setup-seeded S + behaviorspace-run-number`), so that each run can be reproduced exactly. The verification of the
  model against the models and outputs it replaces is summarised in `doc/model_v02_verification.md`.


## 🛠 Installation & requirements

### NetLogo

* **Version:** 6.4 or later; verified with 7.0.4 (the same seed gives identical runs in 6.4.0 and 7.0.4).
  The Latin hypercube runs of the original submission used `kawesqar_v01.nlogo` (see `lhsampling.ipynb`).
* **Download:** [https://ccl.northwestern.edu/netlogo/](https://ccl.northwestern.edu/netlogo/)

### Python environment

* **Python version:** 3.10 or higher
* **Environment setup:**

  ```bash
  conda env create -f environment.yml
  conda activate kawesqar-env
  ```
* **Key packages:** numpy, pandas, matplotlib, scipy, scikit-learn, statsmodels, interpret; graphviz (`dot`) for
  Figure A1.


## 🔁 Reproducing the results

Simulation outputs and derived tables go to `results/` (ignored by git; set `KAWESQAR_RESULTS` to use another
folder). Figures go to `figures/revision/` (`KAWESQAR_FIGURES` to change it).

**1. Latin hypercube (Figures 3, 4, B1, D1, D2).** The design and the cluster scripts are in
`notebooks/lhsampling.ipynb`; the runs use `model/kawesqar_v01.nlogo` (or `kawesqar_v02.nlogo` with its defaults).
`lhs_analysis_exploration.ipynb` computes the stationary state and the stationarity tests, and
`lhs_analysis_clustering_behaviour.ipynb` identifies the behavioural regimes and writes
`results/stationary_summary.csv` and `results/behaviour_clusters_by_experiment.csv` from the raw output
(set `KAWESQAR_LHS_DIR` to its folder).

**2. Additional experiments (Figures 2, C1, C2, E1, E2, F1, F2).** Run them headless with:

```bash
python scripts/run_behaviorspace.py --list       # experiments stored in the model
python scripts/run_behaviorspace.py article      # all experiments of the article (about 15,000 runs of 50,000 ticks)
python scripts/run_behaviorspace.py EXP-012_direct-sweep_net-on-off --netlogo "/Applications/NetLogo 7.0.4"
```

Each experiment writes `results/netlogo/<experiment>.csv`. They can also be run from the BehaviorSpace dialog of
NetLogo (table output, saved with the experiment name in `results/netlogo/`).

**3. Analyses and figures.**

```bash
python scripts/analysis/paths_to_regimes.py      # Appendix C.2, Table C1
python scripts/analysis/uniform_compression.py   # Appendix F
python scripts/analysis/egalitarian.py           # Appendix F
python scripts/figures/ebm_fit.py                # EBM terms (needed by Figures 3 and D2)
python scripts/figures/make_all.py               # every figure of the revised article
python scripts/analysis/reported_values.py       # values quoted in the text, next to the article's values
```

| Article | Data | Script | Output |
|---|---|---|---|
| Figure 2 | EXP-012 | `figures/fig2_theta_harm_maps.py` | `Fig2_theta_harm_maps` |
| Figure 3 | LHS | `figures/ebm_fit.py`, `figures/fig3_ebm_terms.py` | `Fig3_EBM_terms` |
| Figure 4 | LHS | `notebooks/lhs_analysis_clustering_behaviour.ipynb`, `figures/fig4_regimes.py` | `Fig4_regimes` |
| Figure A1 | model code | `figures/figA1_flowchart.dot` (graphviz) | `FigA1_flowchart` |
| Figure A2 | model code | `figures/figA2_payoff_distributions.py` | `FigA2_payoff_distributions` |
| Figure B1 | LHS | `figures/figB1_replicate_dispersion.py` | `FigB1_replicate_dispersion` |
| Appendix C.1 | LHS | `notebooks/lhs_analysis_exploration.ipynb` | stationarity tests |
| Figures C1, C2; Table C1 | EXP-029 | `figures/figC_paths.py`; `analysis/paths_to_regimes.py` | `FigC1_paths_to_regimes`, `FigC2_boundary_multiplicity`; `TableC1` |
| Figures D1, D2 | LHS | `figures/figD_importance.py` | `FigD1_RF_importance`, `FigD2_EBM_importance` |
| Figure E1 | EXP-012, 015, 016, 017 | `figures/figE1_robustness.py` | `FigE1_robustness` |
| Figure E2 | EXP-012 | `figures/figE2_harm_incidence.py` | `FigE2_harm_incidence` |
| Figures F1, F2 | EXP-028, EXP-025 | `figures/figF_social_payoffs.py`; `analysis/egalitarian.py`, `analysis/uniform_compression.py` | `FigF1_egalitarian`, `FigF2_uniform_compression` |
| Values in the text | all | `analysis/reported_values.py` | `results/analysis/reported_values.md` |

The figures in `figures/revision/` are those of the article. With the archived outputs, the scripts reproduce every
number of the NetLogo-based figures and tables exactly. The explainable boosting machine can differ slightly between
platforms (in the fourth decimal of its importances), which does not change Figures 3 and D2 visibly.


## 📝 License

This project is licensed under the **MIT License**. See the LICENSE file for details.

Exception:
The NetLogo model files located at `model/kawesqar_v01.nlogo` and `model/kawesqar_v02.nlogo` are licensed under the
GNU General Public License v3.0 (GPL-3.0), due to their derivation from pre-existing GPL-licensed components. Their
use, modification, and redistribution are governed by the GPL-3.0. All other source code and content in this
repository remain under the MIT License.


## 🧑‍🤝‍🧑 Acknowledgements


The authors would like to thank the participants of the workshop “Advances in Modelling Past Human Ecosystems” (Cologne, 22–24 May 2024), organised by the Network for Agent-based Modelling of Socio-ecological Systems in Archaeology, for their valuable comments and suggestions. We are also grateful to the Santander Supercomputing group at the University of Cantabria for providing access to the Altamira Supercomputer at the Institute of Physics of Cantabria (IFCA-CSIC), a member of the Spanish Supercomputing Network, where the model simulations were performed. Further thanks are due to Archivum Romanum Societatis Iesu–ARSI (Rome, Italy) and Father Wenceslao Soto Artuñedo, SJ, for their support.
This research was funded by multiple sources: the FWO-WOG (W001220N) Network for Agent-based Modelling of Socio-ecological Systems in Archaeology; the Spanish Ministry of Science and Innovation, through the Agencia Estatal de Investigación (AEI), under projects PID2020-118906GB-I00 (Plan Estatal de Investigación Científica y Técnica y de Innovación 2017–2020) and RED2022-134890-T (Excellence Network); the European Union’s Recovery and Resilience Facility–NextGenerationEU, within the framework of the General Invitation of the Spanish Government’s public business entity Red.es to participate in talent attraction and retention programmes (Investment 4, Component 19 of the Recovery, Transformation and Resilience Plan), via the MOMENTUM programme, project MMT24-IMF-02; and the consolidated quality research group of the Generalitat de Catalunya (Catalan Government) 2021-SGR-00696.
Part of the ethnohistorical research was carried out within the framework of the "María Zambrano" Excellence Program of the Ministry of Science, Innovation and Universities of the Government of Spain (European Union, NextGenerationEU), by Ivan Briz i Godino. Additionally, this work was designed within the framework of the 2019–2020 "P. Rockefeller Visiting Scholar" position of Ivan Briz i Godino at the David Rockefeller Center for Latin American Studies (DRCLAS), Harvard University.
