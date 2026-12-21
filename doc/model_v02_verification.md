# Verification of `model/kawesqar_v02.nlogo`

`kawesqar_v02.nlogo` merges into one model the published model (`kawesqar_v01.nlogo`, release v1.0.1, commit
`b1304a2`) and the variants used for the additional experiments of the revised article. The variants were first
developed as separate models; the comments `;; v02 (D-005)`, `(D-009)`, `(D-011)` and `(D-016)` in the code refer
to them:

| Code comment | Variant | Controls | Experiments |
|---|---|---|---|
| D-005 | redistribution and social premium switches; seeded setup; memory of the last 1,000 ticks | `safety-net?`, `hunt-social-premium?`, `fitness-form`, `setup-seeded` | EXP-012 to EXP-018 |
| D-009 | uniform compression of the social payoffs | `social-gap` | EXP-025 |
| D-011 | egalitarian specification | `egalitarian?`, `hunt-premium`, `sharing-sanction` | EXP-028 |
| D-016 | initial populations | `initial-population` | EXP-029 |

The merge changes no computation: with the default values of the new controls, v02 is the published model. This was
checked by running NetLogo 7.0.4 headless and comparing, as text, every value written by BehaviorSpace (43 cases;
**identical in all of them**):

* **A. Model pairs (18 cases, 1,000 ticks, 2 seeds each).** The same configuration and seed in the source model and
  in v02; every output at every tick and the propensities of every agent at the end (18,018 values per case).
  Cases: the published model (4, including θ = 0 and the parameters of LHS experiment 569), D-005 (without
  redistribution, without hunting premium, μ = 0.25, m = 0.05, additive fitness), D-009 (d = 0.1 and 0.05), D-011
  (four combinations of p and s, and `egalitarian?` off) and D-016 (everybody hunts and helps, nobody hunts or helps).
* **B. Archived trajectories of EXP-029 (15 cases, ticks 0–1,000).** The first run of each of the 15 experiments,
  against the archived output (8,008 values per case).
* **C. Archived runs of 50,000 ticks (10 cases).** One or two rows of EXP-012 to 017, 025 and 028: the means of the
  last 1,000 ticks and the final values agree with the archived tables.

The original LHS runs did not use fixed seeds, so they cannot be repeated row by row; their equivalence with v02 is
covered by the A cases of the published model.

SHA-256 of the models compared:

| Model | SHA-256 |
|---|---|
| `kawesqar_v01.nlogo` (b1304a2) | `a57e84df8e578013d7e231aa7ead01f52d756e484e8fcfe1bf5b3448775e55b9` |
| D-005 | `9ad6ddfa3927c685cd23283c930f60aa344b3fb6cf43dac8e44efe9277ca9ba9` |
| D-009 (seeded) | `0a6a79243830fc561d6949c2efc4b065ba5126447e978359d5ce98cfe5cfe130` |
| D-011 | `d3ad38b944de9a585a407b662f1ba273837019a48ce01ebb800e0cb2c70752d2` |
| D-016 | `7ba6fb48fbb41172ccc95524557e2eab78d47ec9524d8a90833f26c621af342a` |
| `kawesqar_v02.nlogo` | `36393552adeb203ac56f780145485342e7cfb6acee404360da9084157be8d6d3` |

Two experiments are written differently in v02 with the same effect: EXP-028 uses `setup-seeded (S + run number)`
instead of `random-seed (S + run number)` followed by `startup` (it does the same and also records `run-seed`), and
the initial populations of EXP-029 are set with the chooser `initial-population`, which runs the same commands in
the same order as the original setup.
