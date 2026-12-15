"""Prepare and execute the applicable NeuralBench grid with Causilo 1.5.

Config validation and collection run on CPU. CUDA evaluation requires a Slurm GPU
allocation. No dataset is counted as completed until all requested seeds pass.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import getpass
import importlib.metadata
import json
import math
import os
from pathlib import Path
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parent
MANUAL = {
    "Hamid2020Tuar", "Harati2015Tuev", "Lopez2017Tuab", "Jack2008Alzheimers",
    "LarsonPrior2013AddingMotor", "LarsonPrior2013AddingStoryMath",
    "LarsonPrior2013AddingWorkingMemory", "VanDijk2022Two", "VanEssen2012HumanRest",
}


def headline(row):
    from neuralbench.aggregator import BenchmarkAggregator
    from neuralbench.plots._constants import DEVICE_TASK_METRICS
    defaults = BenchmarkAggregator.model_fields["loss_to_metric_mapping"].default
    return DEVICE_TASK_METRICS.get(row["modality"], {}).get(
        row["task"], defaults[row["loss"]["name"]]
    )


def experiment(row, cfg):
    from causilo_neuralbench import SpatialExperiment, Experiment
    cls = SpatialExperiment if row["modality"] == "fmri" else Experiment
    exp = cls(**cfg)
    loss = type(exp.loss).__name__
    kind = "classifier" if loss in ("CrossEntropyLoss", "BCEWithLogitsLoss") else "regressor"
    if loss != row["loss"]["name"] or exp.brain_model_config._kind != kind:
        raise ValueError(f"Expected {kind} for {loss} on {row['id']}")
    return exp


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, default=str) + "\n")
    tmp.replace(path)


def configure(root):
    root = root.resolve()
    # Must run before neuralbench is imported: its config is cached at import.
    if "NEURALBENCH_CONFIG" not in os.environ:
        config = json.loads((ROOT / "neuralbench_config.json").read_text())
        config.update(USER=getpass.getuser(), CLUSTER=None, N_CPUS=int(os.environ.get("SLURM_CPUS_PER_TASK", 8)), WANDB_HOST="")
        for key, leaf in [("DATA_DIR", "data"), ("CACHE_DIR", "cache"), ("SAVE_DIR", "experiments")]:
            path = Path(os.environ.get("NEURALBENCH_" + key, root / leaf))
            path.mkdir(parents=True, exist_ok=True)
            config[key] = str(path)
        config_path = root / "neuralbench_config.json"
        atomic_json(config_path, config)
        os.environ["NEURALBENCH_CONFIG"] = str(config_path)
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    os.environ.setdefault("MPLCONFIGDIR", str(root / "runtime" / "mpl"))
    os.environ.setdefault("_MNE_FAKE_HOME_DIR", str(root / "runtime" / "mne"))
    for name in ("MPLCONFIGDIR", "_MNE_FAKE_HOME_DIR"):
        Path(os.environ[name]).mkdir(parents=True, exist_ok=True)
    # PyICU's import name is icu. Neuralset 0.5 checks the distribution name
    # pyicu with find_spec, so expose the installed module under that alias.
    try:
        import icu
    except ImportError:
        pass
    else:
        sys.modules.setdefault("pyicu", icu)


def eligible(row):
    loss = (row.get("loss") or {}).get("name")
    return loss in ("CrossEntropyLoss", "BCEWithLogitsLoss") or (
        loss in ("MSELoss", "MultiLoss") and row.get("output") == 1
    )


def prepare(root):
    manifest = json.loads((ROOT / "results/pair-definitions.json").read_text())
    assert all(row["index"] == i for i, row in enumerate(manifest))
    atomic_json(root / "manifest.json", manifest)
    atomic_json(root / "data_blocked.json", [
        {"id": r["id"], "status": "data_blocked", "manual_studies": r["manual_studies"]}
        for r in manifest if r["manual_studies"]
    ])
    print(json.dumps({"pairs": len(manifest), "seed_runs": 3 * len(manifest), "by_modality": dict(Counter(r["modality"] for r in manifest))}))
    return manifest


def configs_for(row, args):
    device = getattr(args, "device", "cuda:0")
    import causilo_neuralbench as c
    if "Cattan2019Dataset" in row["studies"]:
        from neuralfetch.studies.moabb2025 import Cattan2019Dataset
        # NeuralBench cattan2019vr uses 21 x 60 VR runs. MOABB also enables PC.
        Cattan2019Dataset._dataset_kwargs = {"virtual_reality": True, "screen_display": False}
    from neuralbench.registry import load_model_config
    original = load_model_config(row["baseline"]) if row["baseline"] else {}
    brain = dict(original.get("brain_model_config", {}))
    brain.pop("=replace=", None)
    brain.update(
        name=row["model_class"], causilo_mode=args.mode, causilo_device=device,
        max_context=args.max_context or None, max_features=args.max_features or None,
        use_kv_cache=False,
    )
    overlay = c._make_model_overlay(
        f"causilo_1.5_{args.mode}_{row['model_class']}", row["model_class"],
        causilo_mode=args.mode, causilo_device=device, extra_config=brain,
        clamp_null=row["model_class"] in ("CausiloCovTsLR", "CausiloCovTsRidge", "CausiloXdawnTsLR"),
    )
    overlay["compatible_spaces"] = "all"
    cells = c.build_experiment_configs(
        device=row["modality"], task=row["task"], dataset=row["selector"],
        model=overlay, quiet=True, cluster=None, retry=True,
    )
    selected = []
    for cfg in cells:
        if cfg["seed"] not in args.seeds:
            continue
        cfg["downstream_model_wrapper"] = None
        cfg["lightning_optimizer_config.scheduler"] = None
        cfg["brain_model_config.random_state"] = cfg["seed"]
        cfg["brain_model_config.max_fit_samples"] = args.max_fit_samples
        cfg["data.num_workers"] = 0
        if device == "cpu" or row["studies"][0] in ("Ghassemi2018You", "Rathee2021Magnetoencephalography"):
            cfg["data.study.source.timelines.infra"] = {"backend": "Cached"}
            cfg["data.batch_size"] = 8
        cfg["data.neuro.infra.keep_in_ram"] = False
        cfg["data.test_batch_size"] = 32
        cfg["wandb_config"] = None
        cfg["infra.cluster"] = None
        cfg["infra.gpus_per_node"] = int(device != "cpu")
        cfg["trainer_config.enable_progress_bar"] = False
        selected.append(cfg)
    if len(selected) != len(args.seeds):
        raise ValueError(f"Expected one config per seed, got {len(selected)} for {row['id']}")
    return selected


def provenance(args):
    import torch
    from causilo.model_selection import RUNTIME15_REVISION
    return {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
        "slurm_array_task_id": os.environ.get("SLURM_ARRAY_TASK_ID"),
        "device": args.device,
        "gpu": torch.cuda.get_device_name(0) if args.device != "cpu" and torch.cuda.is_available() else None,
        "mode": args.mode, "max_context_per_member": args.max_context or None,
        "max_features_after_train_only_pca": args.max_features or None,
        "max_fit_samples": args.max_fit_samples,
        "seed_controls_estimator_and_benchmark": True,
        "model_version": "1.5", "model_revision": RUNTIME15_REVISION,
        "packages": {n: importlib.metadata.version(n) for n in ("neuralbench", "neuralset", "neuraltrain", "causilo", "torch", "scikit-learn", "pyriemann")},
    }


def require_gpu_allocation():
    import torch
    if not os.environ.get("SLURM_JOB_ID") or not torch.cuda.is_available():
        raise RuntimeError("GPU evaluation requires an active Slurm allocation with CUDA")


def validate(manifest, args):
    from neuralbench.main import Experiment
    errors = []
    for row in manifest:
        try:
            for cfg in configs_for(row, args):
                exp = experiment(row, cfg)
                assert exp.eval_only and exp.downstream_model_wrapper is None
                assert exp.brain_model_config.causilo_device == args.device
                assert exp.brain_model_config.random_state == exp.seed
        except Exception:
            errors.append({"id": row["id"], "traceback": traceback.format_exc()})
    atomic_json(args.root / "config_validation.json", {"pairs": len(manifest), "errors": errors})
    print(f"Validated {len(manifest) - len(errors)}/{len(manifest)} task-dataset pairs")
    return int(bool(errors))


def run_pair(row, args):
    import pandas as pd
    from neuralbench.main import Experiment
    from neuralbench.aggregator import BenchmarkAggregator
    from dataset_recovery import access_requirements, download_dataset
    if args.device != "cpu":
        require_gpu_allocation()
    folder = args.root / "results" / row["id"]
    state = {"pair": row, "provenance": provenance(args), "status": "running", "seeds": []}
    started = time.monotonic()
    atomic_json(folder / "status.json", state)
    stage = "configuration"
    try:
        cells = configs_for(row, args)
        if args.download:
            missing = access_requirements(row["studies"])
            if row.get("manual_studies") or missing:
                state.update(status="data_blocked", manual_studies=row.get("manual_studies"), reasons=missing)
                atomic_json(folder / "status.json", state)
                return 1
            stage = "dataset_download"
            # A successful source download can be reused by tasks of the same study.
            marker = args.root / "downloaded" / ("--".join(row["studies"]) + ".json")
            data_dir = str(cells[0]["data"]["study"]["source"].get("path", ""))
            if not marker.exists() or json.loads(marker.read_text()).get("data_dir") != data_dir:
                download_dataset(cells[0])
                atomic_json(marker, {"studies": row["studies"], "data_dir": data_dir, "completed_utc": datetime.now(timezone.utc).isoformat()})
        stage = "evaluation"
        results = []
        for cfg in cells:
            seed = cfg["seed"]
            try:
                exp = experiment(row, cfg)
                metrics, _, _, status = BenchmarkAggregator._process_one_experiment(exp, False)
                if metrics is None or status != "completed":
                    raise RuntimeError(f"Evaluation returned {status}")
                key = headline(row)
                if key not in metrics or not math.isfinite(float(metrics[key])):
                    raise ValueError(f"Missing or non-finite headline metric: {key}")
                metrics.update(headline=key, headline_score=metrics[key])
                metrics.update(modality=row["modality"], pair_id=row["id"])
                results.append(metrics)
                pd.DataFrame(results).to_csv(folder / "metrics.csv", index=False)
                state["seeds"].append({"seed": seed, "status": "completed"})
            except Exception:
                state["seeds"].append({"seed": seed, "status": "failed", "traceback": traceback.format_exc()})
            atomic_json(folder / "status.json", state)
        state["status"] = "completed" if len(results) == len(cells) else "failed"
    except Exception:
        state.update(status="failed", stage=stage, traceback=traceback.format_exc())
    state["elapsed_seconds"] = time.monotonic() - started
    state["finished_utc"] = datetime.now(timezone.utc).isoformat()
    atomic_json(folder / "status.json", state)
    print(json.dumps({"id": row["id"], "status": state["status"]}), flush=True)
    return int(state["status"] != "completed")


def check_spatial_factory(args, manifest):
    """Exercise NeuralBench's actual fit path with position-free fMRI batches."""
    from types import SimpleNamespace
    import torch
    row = next(r for r in manifest if r["task"] == "adhd_diagnosis" and r["modality"] == "fmri")
    cfg = configs_for(row, args)[0]
    cfg["compute_class_weights"] = False
    exp = experiment(row, cfg)

    class SampleLoader:
        batch_size = 16
        num_workers = 0

        def __init__(self, seed):
            self.dataset = self
            self.extractors = {"neuro": exp.data.neuro, "target": exp.data.target}
            self.data = {
                "neuro": torch.randn(16, 512, 4, generator=torch.Generator().manual_seed(seed)),
                "target": torch.eye(2).repeat(8, 1),
            }

        def build_dataloader(self, **kwargs):
            return self

        def __iter__(self):
            yield SimpleNamespace(data=self.data)

    exp.prepare_pl_module(SampleLoader(1), SampleLoader(2))
    scores = exp._brain_module.model(SampleLoader(3).data["neuro"])
    assert scores.shape == (16, 2) and torch.isfinite(scores).all()


def smoke(args, manifest):
    import numpy as np
    from causilo import CausiloClassifier, CausiloRegressor
    from sklearn.multiclass import OneVsRestClassifier
    require_gpu_allocation()
    check_spatial_factory(args, manifest)
    from neuralset.events.study import _resolve_study
    missing = {}
    for study in sorted({s for row in manifest for s in row["studies"]}):
        try:
            _resolve_study(study)._check_requirements()
        except ModuleNotFoundError as error:
            missing[study] = str(error)
    atomic_json(args.root / "study_dependency_validation.json", {"studies": 128, "missing": missing})
    if missing:
        raise RuntimeError(f"Study dependency preflight failed: {missing}")
    rng = np.random.default_rng(42)
    x = rng.normal(size=(64, 8)).astype("float32")
    options = dict(model_version="1.5", mode=args.mode, device="cuda:0", random_state=33)
    clf = CausiloClassifier(**options).fit(x[:48], (x[:48, 0] > 0).astype(int))
    probabilities = clf.predict_proba(x[48:])
    assert probabilities.shape == (16, 2) and np.isfinite(probabilities).all()
    np.testing.assert_allclose(probabilities.sum(axis=1), 1, atol=1e-5)
    reg = CausiloRegressor(**options).fit(x[:48], x[:48, 0] + 0.2 * x[:48, 1])
    assert np.isfinite(reg.predict(x[48:])).all()
    multilabel = np.column_stack([x[:48, 0] > 0, x[:48, 1] > 0]).astype(int)
    ovr = OneVsRestClassifier(CausiloClassifier(**options)).fit(x[:48], multilabel)
    assert ovr.predict_proba(x[48:]).shape == (16, 2)
    # Exercise the streamed fMRI adapters with real CUDA heads too.
    import causilo_neuralbench as c
    import torch
    neuro = torch.tensor(rng.normal(size=(64, 32, 4)), dtype=torch.float32)
    for config_class, targets in [
        (c.CausiloSpatialPoolLR, (neuro[:48, 0].mean(dim=1).numpy() > 0).astype(int)),
        (c.CausiloSpatialPoolRidge, neuro[:48].mean(dim=(1, 2)).numpy()),
    ]:
        config = config_class(causilo_device="cuda:0", causilo_mode=args.mode, spatial_bins=8)
        model = config.build(lambda reduce: (reduce(neuro[:48], None), targets))
        assert np.isfinite(model(neuro[48:]).numpy()).all()
    atomic_json(args.root / "synthetic_gpu_smoke.json", {"status": "completed", "provenance": provenance(args)})
    args.seeds = [33]
    row = next(r for r in manifest if r["modality"] == "eeg" and r["task"] == "audiovisual_stimulus")
    return run_pair(row, args)


def collect(args, manifest):
    import pandas as pd
    states, tables = [], []
    for row in manifest:
        folder = args.root / "results" / row["id"]
        state = {"status": "data_blocked" if row.get("manual_studies") else "not_started"}
        if (folder / "status.json").exists():
            state = json.loads((folder / "status.json").read_text())
        states.append({"id": row["id"], "status": state["status"], "completed_seeds": sum(s["status"] == "completed" for s in state.get("seeds", []))})
        completed = {s["seed"] for s in state.get("seeds", []) if s["status"] == "completed"}
        if completed and (folder / "metrics.csv").exists():
            frame = pd.read_csv(folder / "metrics.csv")
            tables.append(frame[frame["seed"].isin(completed)])
    atomic_json(args.root / "summary.json", {"pairs": len(states), "counts": dict(Counter(s["status"] for s in states)), "states": states})
    if tables:
        pd.concat(tables, ignore_index=True).to_csv(args.root / "all_metrics.csv", index=False)
    print(json.dumps(dict(Counter(s["status"] for s in states))))


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("action", choices=["prepare", "validate", "smoke", "run", "collect"])
    parser.add_argument("--root", type=Path, default=ROOT / "artifacts/gpu-suite")
    parser.add_argument("--index", type=int)
    parser.add_argument("--device", choices=["cpu", "cuda:0"], default="cuda:0")
    parser.add_argument("--mode", choices=["default", "light"], default="default")
    parser.add_argument("--seeds", nargs="+", type=int, default=[33, 34, 35])
    parser.add_argument("--max-context", type=int, default=4096, help="Rows per ensemble member; 0 keeps the full fit pool")
    parser.add_argument("--max-features", type=int, default=256, help="Train-only PCA feature budget; 0 disables PCA")
    parser.add_argument("--max-fit-samples", type=int, default=20_000)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if args.action == "smoke" and args.device == "cpu":
        parser.error("The GPU smoke test requires CUDA")
    args.root = args.root.resolve()
    if len(set(args.seeds)) != len(args.seeds) or min(args.max_context, args.max_features) < 0:
        parser.error("Seeds must be unique and budgets non-negative")
    configure(args.root)
    if args.action == "prepare":
        prepare(args.root)
        return 0
    manifest = json.loads((args.root / "manifest.json").read_text())
    import causilo_neuralbench  # Always register custom configs before validation.
    if args.action == "validate":
        return validate(manifest, args)
    if args.action == "smoke":
        return smoke(args, manifest)
    if args.action == "collect":
        collect(args, manifest)
        return 0
    if args.index is None or not 0 <= args.index < len(manifest):
        parser.error("run requires a valid --index")
    return run_pair(manifest[args.index], args)


if __name__ == "__main__":
    sys.exit(main())
