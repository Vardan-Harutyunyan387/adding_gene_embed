"""Transcript embedding integration (Experiment 2 stub)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np


class TranscriptEmbedder(ABC):
    """Interface for loading transcript-level embeddings."""

    @abstractmethod
    def embed_genes(self, gene_ids: list[str]) -> np.ndarray:
        """Return an embedding matrix for the given gene identifiers.

        Args:
            gene_ids: List of gene symbols or IDs.

        Returns:
            Array of shape (n_genes, embedding_dim).
        """


class NullTranscriptEmbedder(TranscriptEmbedder):
    """Placeholder embedder returning zeros."""

    def __init__(self, embedding_dim: int = 128) -> None:
        """Initialize with embedding dimension."""
        self.embedding_dim = embedding_dim

    def embed_genes(self, gene_ids: list[str]) -> np.ndarray:
        """Return zero embeddings."""
        return np.zeros((len(gene_ids), self.embedding_dim), dtype=float)


class EmbeddingConcatTransform:
    """Stub for concatenating expression with transcript embeddings."""

    def __init__(self, embedder: TranscriptEmbedder | None = None) -> None:
        """Initialize with optional embedder."""
        self.embedder = embedder or NullTranscriptEmbedder()

    def fit(self, x: np.ndarray, gene_ids: list[str]) -> EmbeddingConcatTransform:
        """Fit stub (no-op)."""
        _ = (x, gene_ids)
        return self

    def transform(self, x: np.ndarray, gene_ids: list[str]) -> np.ndarray:
        """Concatenate expression with gene embeddings (stub)."""
        embeddings = self.embedder.embed_genes(gene_ids)
        return np.hstack([x, np.tile(embeddings.mean(axis=0), (x.shape[0], 1))])


def cache_path(root: Path, model_name: str) -> Path:
    """Return path for cached embeddings."""
    return root / "data" / "embeddings" / model_name
