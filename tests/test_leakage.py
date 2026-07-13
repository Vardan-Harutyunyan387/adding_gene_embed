"""Tests for leak-free grouped cross-validation."""

from __future__ import annotations

import pandas as pd

from omics_clf.evaluation.nested_cv import _make_outer_cv


def test_grouped_splits_keep_patients_together() -> None:
    """Patients must not appear in both train and test in the same fold."""
    groups = pd.Series(["P1", "P1", "P2", "P2", "P3", "P3"])
    y = pd.Series([0, 1, 0, 1, 0, 1])
    splits = list(_make_outer_cv(y, groups, n_splits=3))
    for train_idx, test_idx in splits:
        train_groups = set(groups.iloc[train_idx])
        test_groups = set(groups.iloc[test_idx])
        assert train_groups.isdisjoint(test_groups)
