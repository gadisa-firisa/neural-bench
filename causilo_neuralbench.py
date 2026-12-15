"""Evaluate Causilo 1.5 tabular foundation model on NeuralBench tasks.

Integrates ``CausiloClassifier`` and ``CausiloRegressor`` as drop-in heads on
NeuralBench's classical neuroimaging feature pipelines (``CovTs``, ``XdawnTs``,
``ChannelMean``, ``SpectrogramMean``) and runs them through NeuralBench's
standard ``BenchmarkAggregator`` evaluation harness.
"""

from __future__ import annotations

import argparse
from copy import copy
import os
import typing as tp
from pathlib import Path

os.environ.setdefault("NEURALBENCH_CONFIG", str(Path(__file__).with_name("neuralbench_config.json")))
_runtime_dir = Path(__file__).with_name("artifacts") / "runtime"
for _cache_name in ("mpl", "mne"):
    (_runtime_dir / _cache_name).mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(_runtime_dir / "mpl"))
os.environ.setdefault("_MNE_FAKE_HOME_DIR", str(_runtime_dir / "mne"))

import pandas as pd
import numpy as np
import torch
from causilo import CausiloClassifier, CausiloRegressor
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.decomposition import PCA
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from neuralbench.baselines import (
    ChannelMeanLR,
    ChannelMeanRidge,
    CoSpectraLogLR,
    CovTsLR,
    CovTsRidge,
    SpectrogramMeanLR,
    SpectrogramMeanRidge,
    MeanSlopeLR,
    SklearnBaselineModel,
    SklearnClassifier,
    SklearnRegressor,
    _FlattenTrials,
    XdawnTsLR,
)
from neuralbench.experiment_config import build_experiment_configs
from neuralbench.main import BenchmarkAggregator, Experiment
from neuralbench.data import _without_augmentations


def _resolve_causilo_device(requested: str) -> str:
    if requested == "mps" and not torch.backends.mps.is_available():
        return "cpu"
    return requested


class _FeatureBudget(TransformerMixin, BaseEstimator):
    """Train-only PCA when handcrafted features exceed the requested budget."""

    def __init__(self, max_features=256, random_state=0):
        self.max_features = max_features
        self.random_state = random_state

    def fit(self, X, y=None):
        self.pca_ = None
        if self.max_features is not None and X.shape[1] > self.max_features:
            self.pca_ = PCA(
                n_components=min(self.max_features, X.shape[0], X.shape[1]),
                svd_solver="randomized", random_state=self.random_state,
            ).fit(X)
        return self

    def transform(self, X):
        return X if self.pca_ is None else self.pca_.transform(X)


class _CausiloFeaturesMixin:
    max_features: int | None = None

    def _build_pipeline(self, **kwargs):
        pipe = super()._build_pipeline(**kwargs)
        if self.max_features is not None:
            pipe.steps.insert(-1, ("feature_budget", _FeatureBudget(self.max_features, self.random_state)))
        return pipe


class _CausiloClassifierHeadMixin(_CausiloFeaturesMixin):
    """Shared Causilo 1.5 classification head configuration."""

    causilo_mode: str = "light"
    causilo_device: str = "mps"
    use_kv_cache: bool = False
    max_context: int | None = None

    def _head(self, target_info: dict[str, tp.Any]) -> tp.Any:
        clf = CausiloClassifier(
            model_version="1.5",
            mode=self.causilo_mode,
            device=_resolve_causilo_device(self.causilo_device),
            use_kv_cache=self.use_kv_cache,
            max_context=self.max_context,
            random_state=self.random_state,
        )
        if target_info["is_multilabel"]:
            return OneVsRestClassifier(clf)
        return clf


class _CausiloRegressorHeadMixin(_CausiloFeaturesMixin):
    """Shared Causilo 1.5 regression head configuration."""

    causilo_mode: str = "light"
    causilo_device: str = "mps"
    use_kv_cache: bool = False
    max_context: int | None = None

    def _head(self, target_info: dict[str, tp.Any]) -> tp.Any:
        return CausiloRegressor(
            model_version="1.5",
            mode=self.causilo_mode,
            device=_resolve_causilo_device(self.causilo_device),
            use_kv_cache=self.use_kv_cache,
            max_context=self.max_context,
            random_state=self.random_state,
        )


class CausiloCovTsLR(_CausiloClassifierHeadMixin, CovTsLR):
    """Covariances + Shrinkage + TangentSpace + StandardScaler + Causilo 1.5."""


class CausiloXdawnTsLR(_CausiloClassifierHeadMixin, XdawnTsLR):
    """XdawnCovariances + Shrinkage + TangentSpace + StandardScaler + Causilo 1.5."""


class CausiloChannelMeanLR(_CausiloClassifierHeadMixin, ChannelMeanLR):
    """Channel-mean features + StandardScaler + Causilo 1.5."""


class CausiloSpectrogramMeanLR(_CausiloClassifierHeadMixin, SpectrogramMeanLR):
    """Spectrogram-mean features + StandardScaler + Causilo 1.5."""


class CausiloCovTsRidge(_CausiloRegressorHeadMixin, CovTsRidge):
    """Covariances + Shrinkage + TangentSpace + StandardScaler + Causilo 1.5 Regressor."""


class CausiloChannelMeanRidge(_CausiloRegressorHeadMixin, ChannelMeanRidge):
    """Streamed channel-mean features for scalar regression."""


class CausiloSpectrogramMeanRidge(_CausiloRegressorHeadMixin, SpectrogramMeanRidge):
    """Streamed spectral features for scalar regression."""


class CausiloMeanSlopeLR(_CausiloClassifierHeadMixin, MeanSlopeLR):
    """fNIRS window means and slopes."""


class CausiloCoSpectraLogLR(_CausiloClassifierHeadMixin, CoSpectraLogLR):
    """Steady-state spectral features."""


def _spatial_window_mean(x, bins):
    if x.ndim != 3:
        raise ValueError(f"Expected (batch, spatial locations, time), got {x.shape}")
    return torch.nn.functional.adaptive_avg_pool1d(
        x.float().mean(dim=-1).unsqueeze(1), bins,
    ).transpose(1, 2)


class _SpatialPoolModel(SklearnBaselineModel):
    def __init__(self, *args, spatial_bins, **kwargs):
        super().__init__(*args, **kwargs)
        self.spatial_bins = spatial_bins

    def forward(self, x, **kwargs):
        return super().forward(_spatial_window_mean(x, self.spatial_bins), **kwargs)


def _stream_fmri(loaders, reduce, scaler):
    features, targets = [], []
    for loader in loaders:
        if loader is None:
            continue
        dataset = copy(loader.dataset)
        dataset.extractors = {
            key: _without_augmentations(dataset.extractors[key])
            for key in ("neuro", "target")
        }
        for batch in dataset.build_dataloader(batch_size=loader.batch_size, num_workers=0):
            features.append(reduce(batch.data["neuro"], None).detach().cpu())
            targets.append(batch.data["target"].detach().cpu())
    y = torch.cat(targets)
    return torch.cat(features), scaler.transform(y) if scaler is not None else y


class SpatialExperiment(Experiment):
    def prepare_pl_module(self, train_loader, val_loader=None):
        # NeuralBench 0.5's reduced loader unconditionally reads MNE positions.
        # Defer scaling until the parent has fitted its train-only target scaler.
        config = self.brain_model_config
        config._fmri_loader = lambda reduce: _stream_fmri(
            (train_loader, val_loader), reduce, self.target_scaler
        )
        try:
            super().prepare_pl_module(train_loader, val_loader)
        finally:
            config._fmri_loader = None


class _SpatialPoolConfig:
    spatial_bins: int = 256
    _fmri_loader = None

    def build(self, load_reduced_neuro_targets=None, frequency=None):
        load_reduced_neuro_targets = self._fmri_loader or load_reduced_neuro_targets
        if load_reduced_neuro_targets is None:
            raise ValueError("Spatial pooling requires a streaming fit loader")
        X, y = load_reduced_neuro_targets(
            lambda x, positions: _spatial_window_mean(x, self.spatial_bins)
        )
        return self._build_from_arrays(X, y, frequency=frequency)

    def _build_pipeline(self, **kwargs):
        return make_pipeline(_FlattenTrials(), StandardScaler(), self._head(kwargs["target_info"]))

    def _wrap_pipeline(self, pipe, output_dim):
        return _SpatialPoolModel(pipe, kind=self._kind, output_dim=output_dim, spatial_bins=self.spatial_bins)


class CausiloSpatialPoolLR(_CausiloClassifierHeadMixin, _SpatialPoolConfig, SklearnClassifier):
    """Exploratory fMRI features: window mean in 256 fixed spatial bins."""


class CausiloSpatialPoolRidge(_CausiloRegressorHeadMixin, _SpatialPoolConfig, SklearnRegressor):
    """Scalar regression from the same streamed fMRI representation."""


def _make_model_overlay(
    label: str,
    cls_name: str,
    *,
    causilo_mode: str = "light",
    causilo_device: str = "mps",
    clamp_null: bool = True,
    disable_wrapper: bool = True,
    extra_config: dict[str, tp.Any] | None = None,
) -> dict[str, tp.Any]:
    brain_cfg: dict[str, tp.Any] = {
        "=replace=": True,
        "name": cls_name,
        "causilo_mode": causilo_mode,
        "causilo_device": causilo_device,
    }
    if extra_config:
        brain_cfg.update(extra_config)
    overlay: dict[str, tp.Any] = {
        "brain_model_name": label,
        "eval_only": True,
        "brain_model_config": brain_cfg,
        "trainer_config": {"n_epochs": 1, "limit_train_batches": 1},
        "lightning_optimizer_config": {"optimizer": {"lr": 0.0}, "scheduler": None},
    }
    if disable_wrapper:
        overlay["downstream_model_wrapper"] = {
            "channel_adapter_config": None,
            "aggregation": None,
            "probe_config": None,
        }
    if clamp_null:
        overlay["data"] = {"neuro": {"clamp": None}}
    return overlay


MODEL_SPECS: dict[str, tp.Callable[[str, str], dict[str, tp.Any]]] = {
    "causilo_xdawn_ts": lambda mode, dev: _make_model_overlay(
        f"causilo_1.5_{mode}_xdawn_ts",
        "CausiloXdawnTsLR",
        causilo_mode=mode,
        causilo_device=dev,
        extra_config={"xdawn_nfilter": 4, "xdawn_target_class": -1},
    ),
    "causilo_cov_ts": lambda mode, dev: _make_model_overlay(
        f"causilo_1.5_{mode}_cov_ts",
        "CausiloCovTsLR",
        causilo_mode=mode,
        causilo_device=dev,
        extra_config={"cov_estimator": "oas", "ts_metric": "riemann"},
    ),
    "causilo_channel_mean": lambda mode, dev: _make_model_overlay(
        f"causilo_1.5_{mode}_channel_mean",
        "CausiloChannelMeanLR",
        causilo_mode=mode,
        causilo_device=dev,
        clamp_null=False,
        disable_wrapper=True,
        extra_config={"n_brain_volumes": 8},
    ),
    "causilo_spectrogram_mean": lambda mode, dev: _make_model_overlay(
        f"causilo_1.5_{mode}_spectrogram_mean",
        "CausiloSpectrogramMeanLR",
        causilo_mode=mode,
        causilo_device=dev,
        clamp_null=False,
        disable_wrapper=True,
        extra_config={"n_brain_volumes": 8, "n_fft": 64},
    ),
    "causilo_cov_ts_reg": lambda mode, dev: _make_model_overlay(
        f"causilo_1.5_{mode}_cov_ts_reg",
        "CausiloCovTsRidge",
        causilo_mode=mode,
        causilo_device=dev,
        extra_config={"cov_estimator": "oas", "ts_metric": "riemann"},
    ),
}


def run_causilo_experiments(
    device_modality: str,
    task: str,
    models: list[str],
    *,
    causilo_mode: str = "light",
    causilo_device: str = "mps",
    dataset: str | None = None,
    download: bool = False,
    output_csv: str | None = None,
) -> pd.DataFrame:
    """Run Causilo 1.5 variants and return NeuralBench test metrics."""
    all_configs = []
    for key in models:
        if key not in MODEL_SPECS:
            raise ValueError(f"Unknown Causilo model key {key!r}. Choose from {sorted(MODEL_SPECS)}")
        overlay = MODEL_SPECS[key](causilo_mode, causilo_device)
        cfgs = build_experiment_configs(
            device=device_modality,
            task=task,
            dataset=dataset,
            model=overlay,
            download=download,
            quiet=False,
        )
        # Inline models receive NeuralBench's foundation-model adaptation
        # overlay after our model overlay. These fit-once predictors already
        # produce class probabilities / regression outputs: never probe them.
        for cfg in cfgs:
            cfg["downstream_model_wrapper"] = None
            cfg["lightning_optimizer_config.scheduler"] = None
            cfg["data.num_workers"] = 0
        all_configs.extend(cfgs)

    agg = BenchmarkAggregator(experiments=all_configs, debug=True)  # type: ignore[arg-type]
    agg.prepare()
    df = pd.DataFrame(agg.collect(cached_only=True))
    if len(df) != len(all_configs):
        raise RuntimeError(f"Only {len(df)}/{len(all_configs)} experiments completed")
    if output_csv:
        df.to_csv(output_csv, index=False)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Causilo 1.5 on NeuralBench.")
    parser.add_argument("modality", help="NeuralBench device modality (e.g. eeg, fmri, meg)")
    parser.add_argument("task", help="NeuralBench task name (e.g. audiovisual_stimulus, p3)")
    parser.add_argument(
        "--models",
        nargs="+",
        default=["causilo_xdawn_ts", "causilo_channel_mean", "causilo_cov_ts"],
        help="Causilo pipeline variants to run",
    )
    parser.add_argument("--mode", default="light", choices=["light", "default"])
    parser.add_argument("--causilo-device", default="mps", choices=["mps", "cpu", "auto", "cuda", "cuda:0"])
    parser.add_argument("--dataset", default=None)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--output-csv", default=None)
    args = parser.parse_args()

    df = run_causilo_experiments(
        args.modality,
        args.task,
        args.models,
        causilo_mode=args.mode,
        causilo_device=args.causilo_device,
        dataset=args.dataset,
        download=args.download,
        output_csv=args.output_csv,
    )
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
