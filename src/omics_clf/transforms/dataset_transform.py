"""Sklearn-compatible expression transforms."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.decomposition import NMF, PCA
from sklearn.preprocessing import StandardScaler


class DatasetTransform(BaseEstimator, TransformerMixin):
    """Modality-aware dataset-level expression transform."""

    def __init__(self, name: str = "delta_ct", n_components: int = 50) -> None:
        """Initialize the transform.

        Args:
            name: Transform identifier from the catalog.
            n_components: Components for PCA/NMF transforms.
        """
        self.name = name
        self.n_components = n_components
        self._inner: TransformerMixin | None = None

    def fit(self, x: pd.DataFrame | np.ndarray, y: Any = None) -> DatasetTransform:
        """Fit inner transformers when needed."""
        _ = y
        array = self._to_array(x)
        transformed = self._apply_name(array, fit=True)
        if self.name in {"pca", "nmf"}:
            self._inner.fit(transformed)
        elif self.name == "zscore":
            self._inner = StandardScaler()
            self._inner.fit(transformed)
        return self

    def transform(self, x: pd.DataFrame | np.ndarray) -> np.ndarray:
        """Apply the dataset transform."""
        array = self._to_array(x)
        transformed = self._apply_name(array, fit=False)
        if self.name in {"pca", "nmf", "zscore"} and self._inner is not None:
            return self._inner.transform(transformed)
        return transformed

    def _to_array(self, x: pd.DataFrame | np.ndarray) -> np.ndarray:
        if isinstance(x, pd.DataFrame):
            return x.to_numpy(dtype=float)
        return np.asarray(x, dtype=float)

    def _apply_name(self, array: np.ndarray, fit: bool) -> np.ndarray:
        if self.name == "delta_ct" or self.name == "raw_counts":
            return array
        if self.name == "neg_delta_ct":
            return -array
        if self.name in {"log2_expr", "log2", "log1p"}:
            shifted = array - np.nanmin(array, axis=1, keepdims=True) + 1.0
            if self.name == "log1p":
                return np.log1p(np.maximum(shifted, 0))
            return np.log2(np.maximum(shifted, 0))
        if self.name == "median_of_ratios":
            return self._median_of_ratios(array)
        if self.name == "tmm":
            return self._median_of_ratios(array)
        if self.name == "tpm":
            return self._tpm(array)
        if self.name == "vst":
            return np.log2(self._median_of_ratios(array) + 1.0)
        if self.name == "zscore":
            return array
        if self.name == "pca":
            if fit or self._inner is None:
                n_comp = min(self.n_components, array.shape[1], max(1, array.shape[0] - 1))
                self._inner = PCA(n_components=n_comp, random_state=42)
            return array
        if self.name == "nmf":
            if fit or self._inner is None:
                n_comp = min(self.n_components, array.shape[1], max(1, array.shape[0] - 1))
                self._inner = NMF(n_components=n_comp, random_state=42, max_iter=500)
            return np.maximum(array, 0)
        return array

    @staticmethod
    def _median_of_ratios(array: np.ndarray) -> np.ndarray:
        """Compute median-of-ratios normalization per sample."""
        with np.errstate(divide="ignore", invalid="ignore"):
            log_data = np.log1p(np.maximum(array, 0))
            geo_means = np.nanmean(log_data, axis=0, keepdims=True)
            ratios = log_data - geo_means
            size_factors = np.nanmedian(ratios, axis=1, keepdims=True)
            return log_data - size_factors

    @staticmethod
    def _tpm(array: np.ndarray) -> np.ndarray:
        """Approximate TPM using per-sample scaling when gene lengths are unavailable."""
        totals = np.nansum(array, axis=1, keepdims=True)
        totals = np.where(totals == 0, 1.0, totals)
        return (array / totals) * 1e6


def get_model_scaler() -> StandardScaler:
    """Return a standard scaler for linear models."""
    return StandardScaler()
