# Causilo 1.5 on NeuralBench

[Read the results and continuation guide](results/report.md). As of 15 December 2026, 81 of 161 task–dataset pairs have all three seeds. Pair 072 has one saved score. The remaining 80 pairs need 239 seed evaluations.

| File | Contents |
|---|---|
| [Seed scores](results/seed-scores.csv) | 244 original scores in raw metric units |
| [Remaining evaluations](results/remaining.csv) | Missing seeds, blockers and next steps |
| [Pair definitions](results/pair-definitions.json) | Frozen evaluation catalog with model and dataset selectors |
| [Study requirements](study_requirements.json) | Additional packages by study |

## Set up

Use Python 3.12. Run these commands from the checkout root in a shell with a fresh environment.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python gpu_suite.py prepare
python -m unittest discover -s tests
python gpu_suite.py validate --device cpu
```

Preparation copies the frozen catalog into the working directory under `artifacts/gpu-suite/`. Validation checks experiment configurations without evaluating models. Install any additional packages listed for the chosen study before downloading its data. Some studies require provider approval, manual staging or additional derivatives. See the report for details.

## Continue the evaluation

For pair 072, seed 33 is already in the published snapshot. Run only the two missing seeds. This example downloads the MNE sample and may fetch model weights.

```sh
python gpu_suite.py run --device cpu --index 72 --seeds 34 35 --download
python gpu_suite.py collect
```

Use the integer pair index without leading zeros. For CUDA use `--device cuda:0` inside a Slurm GPU allocation. The runner uses the default Causilo 1.5 mode. The feature adapters are in `causilo_neuralbench.py` and study download fixes in `dataset_recovery.py`.

New metrics and status files appear in `artifacts/gpu-suite/results/`. Collection summarizes that working directory only. Merge new scores with the frozen snapshot by pair, metric and seed before calculating three-seed means. Repeating a pair can overwrite its working outputs. To isolate another attempt pass the same fresh `--root` to prepare, run and collect.

## Data handling

The checkout contains evaluation code and derived scores. Obtain datasets and model weights separately under their respective terms. Use environment variables for credentials and keep generated files outside version control. The Git ignore rules allow only the handover files and selected source files by default.
