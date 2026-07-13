"""Download GEO dataset files."""

from __future__ import annotations

import gzip
import shutil
import urllib.request
from pathlib import Path

GEO_FTP_TEMPLATE = (
    "https://ftp.ncbi.nlm.nih.gov/geo/series/{series_dir}/{geo_id}/soft/{geo_id}_family.soft.gz"
)


def series_ftp_dir(geo_id: str) -> str:
    """Build the FTP series subdirectory for a GEO accession.

    Args:
        geo_id: GEO series accession.

    Returns:
        Series directory name (e.g. ``GSE94nnn``).
    """
    numeric = geo_id.upper().replace("GSE", "")
    if len(numeric) <= 3:
        prefix = numeric
        return f"GSE{prefix}nnn"
    prefix = numeric[:-3]
    return f"GSE{prefix}nnn"


def download_geo_soft(geo_id: str, output_path: Path) -> Path:
    """Download the GEO family SOFT file.

    Args:
        geo_id: GEO series accession.
        output_path: Destination path for the ``.soft.gz`` file.

    Returns:
        Path to the downloaded file.
    """
    url = GEO_FTP_TEMPLATE.format(
        series_dir=series_ftp_dir(geo_id),
        geo_id=geo_id.upper(),
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with (
        urllib.request.urlopen(url, timeout=120) as response,  # noqa: S310
        output_path.open("wb") as handle,
    ):
        shutil.copyfileobj(response, handle)
    return output_path


def read_soft_text(soft_gz_path: Path) -> str:
    """Read a gzipped SOFT file as text.

    Args:
        soft_gz_path: Path to ``*_family.soft.gz``.

    Returns:
        Decoded SOFT file content.
    """
    with gzip.open(soft_gz_path, "rt", encoding="utf-8", errors="replace") as handle:
        return handle.read()
