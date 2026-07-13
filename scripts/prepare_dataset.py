"""Prepare a fetched dataset for classification."""

from __future__ import annotations

import argparse
import sys

from omics_clf.data.prepare import prepare_dataset


def main(argv: list[str] | None = None) -> int:
    """Parse raw GEO data and write processed artifacts.

    Args:
        argv: Optional command-line arguments.

    Returns:
        Exit code (0 on success).
    """
    parser = argparse.ArgumentParser(description="Prepare a GEO dataset.")
    parser.add_argument("--geo", required=True, help="GEO accession (e.g. GSE94873)")
    args = parser.parse_args(argv)

    try:
        artifacts = prepare_dataset(args.geo)
    except Exception as exc:  # noqa: BLE001
        print(f"prepare failed: {exc}", file=sys.stderr)
        return 1

    for name, path in artifacts.items():
        print(f"{name}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
