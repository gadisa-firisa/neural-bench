"""CPU checks for new feature adapters and GPU-allocation enforcement."""
import os
import unittest
from unittest.mock import patch

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
import torch

import causilo_neuralbench as c
from gpu_suite import eligible, require_gpu_allocation


class GPUAdapterTests(unittest.TestCase):
    def test_pca_is_fitted_on_train_only_and_preserves_query_rows(self):
        rng = np.random.default_rng(5)
        train, query = rng.normal(size=(30, 20)), rng.normal(size=(7, 20)) + 100
        budget = c._FeatureBudget(6, 33).fit(train)
        fitted_mean = budget.pca_.mean_.copy()
        self.assertEqual(budget.transform(query).shape, (7, 6))
        np.testing.assert_array_equal(budget.pca_.mean_, fitted_mean)
        np.testing.assert_allclose(fitted_mean, train.mean(axis=0))
        passthrough = c._FeatureBudget(32).fit(train)
        np.testing.assert_array_equal(passthrough.transform(query), query)

    def test_streamed_fmri_classifier_replays_the_same_reduction(self):
        rng = np.random.default_rng(6)
        x = torch.tensor(rng.normal(size=(40, 30, 5)), dtype=torch.float32)
        y = (x[:, :15].mean(dim=(1, 2)) > 0).numpy().astype(int)
        query = torch.tensor(rng.normal(size=(9, 30, 5)), dtype=torch.float32)
        with patch.object(c, "CausiloClassifier", return_value=LogisticRegression()):
            config = c.CausiloSpatialPoolLR(spatial_bins=8, max_features=4)
            model = config.build(lambda reduce: (reduce(x, None), y))
        actual = model(query).numpy()
        expected = model._pipe.predict_proba(c._spatial_window_mean(query, 8).numpy())
        np.testing.assert_allclose(actual, expected, atol=1e-6)
        self.assertEqual(actual.shape, (9, 2))
        np.testing.assert_allclose(actual.sum(axis=1), 1, atol=1e-6)

    def test_streamed_fmri_regressor_supports_scalar_targets(self):
        rng = np.random.default_rng(7)
        x = torch.tensor(rng.normal(size=(40, 32, 4)), dtype=torch.float32)
        y = x.mean(dim=(1, 2)).numpy()
        with patch.object(c, "CausiloRegressor", return_value=LinearRegression()):
            config = c.CausiloSpatialPoolRidge(spatial_bins=8)
            model = config.build(lambda reduce: (reduce(x, None), y))
        actual = model(x).numpy()
        self.assertEqual(actual.shape, (40, 1))
        np.testing.assert_allclose(actual[:, 0], y, atol=1e-6)

    def test_retrieval_and_vector_targets_are_excluded(self):
        self.assertTrue(eligible({"loss": {"name": "MultiLoss"}, "output": 1}))
        self.assertFalse(eligible({"loss": {"name": "MSELoss"}, "output": 20}))
        self.assertFalse(eligible({"loss": {"name": "ClipLoss"}, "output": 1024}))

    def test_visible_gpu_alone_does_not_authorize_login_node_work(self):
        with patch.dict(os.environ, {}, clear=True), patch("torch.cuda.is_available", return_value=True):
            with self.assertRaisesRegex(RuntimeError, "Slurm allocation"):
                require_gpu_allocation()
