"""Fetch a GEO dataset."""

from __future__ import annotations

import argparse
import sys

from omics_clf.data.prepare import fetch_dataset


def main(argv: list[str] | None = None) -> int:
    """Download raw GEO files for a dataset.

    Args:
        argv: Optional command-line arguments.

    Returns:
        Exit code (0 on success).
    """
    parser = argparse.ArgumentParser(description="Download a GEO dataset.")
    parser.add_argument("--geo", required=True, help="GEO accession (e.g. GSE94873)")
    args = parser.parse_args(argv)

    try:
        path = fetch_dataset(args.geo)
    except Exception as exc:  # noqa: BLE001
        print(f"fetch failed: {exc}", file=sys.stderr)
        return 1

    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
