"""Parse GEO SOFT files into expression and sample tables."""

from __future__ import annotations

import re
from typing import Any

import pandas as pd


def _parse_characteristics(sample_block: str) -> dict[str, Any]:
    """Extract sample characteristics from a SOFT sample block."""
    characteristics: dict[str, Any] = {}
    for line in sample_block.splitlines():
        if not line.startswith("!Sample_characteristics_ch1 = "):
            continue
        body = line.split("=", 1)[1].strip()
        if ":" not in body:
            continue
        key, value = body.split(":", 1)
        key = key.strip().lower()
        value = value.strip()
        characteristics[key] = value
    return characteristics


def _extract_field(sample_block: str, field: str) -> str | None:
    """Extract a single ``!Sample_*`` field value."""
    match = re.search(rf"^!Sample_{field} = (.+)$", sample_block, re.MULTILINE)
    return match.group(1).strip() if match else None


def _normalize_patient_id(title: str) -> str:
    """Derive a patient identifier from a GSE94873 sample title."""
    title = title.strip()
    if title.startswith("Pre "):
        return title.replace("Pre ", "P", 1)
    if title.startswith("Post "):
        return title.replace("Post ", "P", 1)
    if title.startswith("Pre") and len(title) > 3:
        return "P" + title[3:]
    if title.startswith("Post") and len(title) > 4:
        return "P" + title[4:]
    return title


def _parse_timepoint(source_name: str | None) -> str | None:
    """Map source name to pre/post timepoint."""
    if source_name is None:
        return None
    lowered = source_name.lower()
    if "pretreatment" in lowered or "pre-treatment" in lowered:
        return "pre"
    if "post" in lowered:
        return "post"
    return None


def _parse_cohort(description: str | None) -> str | None:
    """Map sample description to discovery/validation cohort."""
    if description is None:
        return None
    if "phase iii" in description.lower():
        return "discovery"
    if "phase iib" in description.lower() or "phase ii" in description.lower():
        return "validation"
    return None


def _parse_platform_gene_map(soft_text: str) -> dict[str, str]:
    """Parse platform table ID_REF to gene symbol mapping."""
    platform_start = soft_text.find("^PLATFORM = ")
    if platform_start == -1:
        return {}
    platform_block = soft_text[platform_start:].split("^SAMPLE = ")[0]
    table_start = platform_block.find("!platform_table_begin")
    table_end = platform_block.find("!platform_table_end")
    if table_start == -1 or table_end == -1:
        return {}
    mapping: dict[str, str] = {}
    for line in platform_block[table_start:table_end].splitlines():
        if not line or line.startswith("!") or line.startswith("ID\t"):
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        mapping[parts[0]] = parts[1]
    return mapping


def parse_gse94873_soft(soft_text: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Parse GSE94873 SOFT text into expression and sample metadata.

    Args:
        soft_text: Full SOFT file content.

    Returns:
        Tuple of (expression matrix genes x samples, sample metadata).
    """
    gene_map = _parse_platform_gene_map(soft_text)
    sample_blocks = soft_text.split("^SAMPLE = ")[1:]
    sample_records: list[dict[str, Any]] = []
    expression_columns: dict[str, pd.Series] = {}

    for block in sample_blocks:
        gsm = _extract_field(block, "geo_accession")
        title = _extract_field(block, "title") or ""
        source_name = _extract_field(block, "source_name_ch1")
        description = _extract_field(block, "description")
        characteristics = _parse_characteristics(block)

        response_raw = characteristics.get("immunotherapy response (responder=1 nonresponder=0)")
        survival_raw = characteristics.get("survival status 12 months (1=alive 0=dead)")
        diarrhea_raw = characteristics.get("worst diarrhea grade")

        record: dict[str, Any] = {
            "sample_id": gsm,
            "title": title,
            "patient_id": _normalize_patient_id(title),
            "source_name": source_name,
            "timepoint": _parse_timepoint(source_name),
            "cohort": _parse_cohort(description),
            "description": description,
            "gender": characteristics.get("gender"),
            "age": characteristics.get("age"),
            "cancer_stage": characteristics.get("cancer stage"),
            "immunotherapy_response": int(response_raw) if response_raw is not None else None,
            "survival_12m": int(survival_raw) if survival_raw is not None else None,
            "worst_diarrhea_grade": None
            if diarrhea_raw in (None, "NA")
            else int(diarrhea_raw),
        }
        sample_records.append(record)

        table_start = block.find("!sample_table_begin")
        table_end = block.find("!sample_table_end")
        if table_start == -1 or table_end == -1 or gsm is None:
            continue
        table_text = block[table_start:table_end]
        id_to_value: dict[str, float] = {}
        for line in table_text.splitlines():
            if line.startswith("!") or line.startswith("ID_REF"):
                continue
            parts = line.split("\t")
            if len(parts) != 2:
                continue
            value = parts[1].strip()
            if value.upper() in {"NULL", "NA", ""}:
                continue
            id_to_value[parts[0]] = float(value)
        if not id_to_value:
            continue
        genes = [gene_map.get(ref, ref) for ref in id_to_value]
        values = list(id_to_value.values())
        expression_columns[gsm] = pd.Series(values, index=genes, name=gsm)

    samples = pd.DataFrame(sample_records).set_index("sample_id")
    expression = pd.DataFrame(expression_columns)
    expression.index.name = "gene"
    return expression, samples


def build_patient_table(samples: pd.DataFrame) -> pd.DataFrame:
    """Build a patient-level table from sample metadata.

    Args:
        samples: Sample metadata indexed by sample_id.

    Returns:
        One row per patient with pre-treatment labels where available.
    """
    pre_samples = samples[samples["timepoint"] == "pre"].copy()
    if pre_samples.empty:
        return samples.drop_duplicates(subset=["patient_id"]).set_index("patient_id")

    label_cols = [
        "immunotherapy_response",
        "survival_12m",
        "cancer_stage",
        "worst_diarrhea_grade",
        "cohort",
        "gender",
        "age",
    ]
    patient = (
        pre_samples.reset_index()
        .drop_duplicates(subset=["patient_id"])
        .set_index("patient_id")[label_cols]
    )
    return patient
