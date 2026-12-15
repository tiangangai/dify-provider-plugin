#!/usr/bin/env python3
"""Validate model-catalog/models.yaml.

The catalog is the single source of truth for model metadata. This validator
keeps it structurally correct; tests/test_catalog.py keeps the Dify plugin's
model declarations in sync with it.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

import yaml

DEFAULT_CATALOG = Path(__file__).resolve().parents[1] / "model-catalog" / "models.yaml"

MODEL_TYPES = {"llm", "text-embedding", "rerank"}
FEATURES = {"tool-call", "vision"}
ENDPOINTS = {"token-api", "token-plan"}
STATUSES = {"active", "deprecated"}
IGNORED_CATEGORIES = {"llm-unavailable", "video", "image", "tts", "audio", "other"}


def _is_date(value) -> bool:
    if not isinstance(value, str):
        return False
    try:
        dt.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _is_non_empty_str(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_catalog(data: dict) -> list[str]:
    errors: list[str] = []

    if not isinstance(data, dict):
        return ["catalog root must be a mapping"]

    for key in ("version", "updated_at", "endpoints", "models", "ignored"):
        if key not in data:
            errors.append(f"missing top-level key: {key}")
    if errors:
        return errors

    if not isinstance(data["version"], int) or data["version"] < 1:
        errors.append("version must be a positive integer")

    if not _is_date(data["updated_at"]):
        errors.append("updated_at must be YYYY-MM-DD")

    endpoints = data["endpoints"]
    if not isinstance(endpoints, dict):
        errors.append("endpoints must be a mapping")
    else:
        for name in ENDPOINTS:
            if not _is_non_empty_str(endpoints.get(name)):
                errors.append(f"endpoints.{name} must be a non-empty URL string")
        for name in endpoints:
            if name not in ENDPOINTS:
                errors.append(f"unknown endpoint: {name}")

    models = data["models"]
    if not isinstance(models, list) or not models:
        errors.append("models must be a non-empty list")
        models = []

    seen_ids: set[str] = set()
    for index, model in enumerate(models):
        prefix = f"models[{index}]"
        if not isinstance(model, dict):
            errors.append(f"{prefix} must be a mapping")
            continue

        model_id = model.get("id")
        if not _is_non_empty_str(model_id):
            errors.append(f"{prefix}.id must be a non-empty string")
        elif model_id in seen_ids:
            errors.append(f"duplicate model id: {model_id}")
        else:
            seen_ids.add(model_id)

        model_type = model.get("type")
        if model_type not in MODEL_TYPES:
            errors.append(f"{prefix}.type must be one of {sorted(MODEL_TYPES)}")

        label = model.get("label")
        if not isinstance(label, dict):
            errors.append(f"{prefix}.label must be a mapping")
        else:
            for language in ("en_US", "zh_Hans"):
                if not _is_non_empty_str(label.get(language)):
                    errors.append(f"{prefix}.label.{language} must be non-empty")

        context_size = model.get("context_size")
        if not isinstance(context_size, int) or context_size < 1:
            errors.append(f"{prefix}.context_size must be a positive integer")

        features = model.get("features")
        if not isinstance(features, list):
            errors.append(f"{prefix}.features must be a list")
            features = []
        else:
            for feature in features:
                if feature not in FEATURES:
                    errors.append(f"{prefix}.features contains unknown value: {feature}")
            if len(features) != len(set(features)):
                errors.append(f"{prefix}.features contains duplicates")
            if model_type != "llm" and features:
                errors.append(f"{prefix}.features must be empty for {model_type}")

        model_endpoints = model.get("endpoints")
        if not isinstance(model_endpoints, list) or not model_endpoints:
            errors.append(f"{prefix}.endpoints must be a non-empty list")
        else:
            for endpoint in model_endpoints:
                if endpoint not in ENDPOINTS:
                    errors.append(f"{prefix}.endpoints contains unknown value: {endpoint}")
            if len(model_endpoints) != len(set(model_endpoints)):
                errors.append(f"{prefix}.endpoints contains duplicates")

        if model.get("status") not in STATUSES:
            errors.append(f"{prefix}.status must be one of {sorted(STATUSES)}")

        if not _is_date(model.get("verified_at")):
            errors.append(f"{prefix}.verified_at must be YYYY-MM-DD")

        if "source" in model and not _is_non_empty_str(model["source"]):
            errors.append(f"{prefix}.source must be a non-empty string when present")
        if "notes" in model and not _is_non_empty_str(model["notes"]):
            errors.append(f"{prefix}.notes must be a non-empty string when present")

    ignored = data["ignored"]
    if not isinstance(ignored, list):
        errors.append("ignored must be a list")
        ignored = []

    ignored_ids: set[str] = set()
    ignored_prefixes: set[str] = set()
    for index, entry in enumerate(ignored):
        prefix = f"ignored[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix} must be a mapping")
            continue

        has_id = "id" in entry
        has_prefix = "prefix" in entry
        if has_id == has_prefix:
            errors.append(f"{prefix} must contain exactly one of id/prefix")
            continue

        if has_id:
            value = entry["id"]
            if not _is_non_empty_str(value):
                errors.append(f"{prefix}.id must be a non-empty string")
            elif value in seen_ids:
                errors.append(f"{prefix}.id duplicates a catalog model: {value}")
            elif value in ignored_ids:
                errors.append(f"duplicate ignored id: {value}")
            else:
                ignored_ids.add(value)
        else:
            value = entry["prefix"]
            if not _is_non_empty_str(value):
                errors.append(f"{prefix}.prefix must be a non-empty string")
            elif value in ignored_prefixes:
                errors.append(f"duplicate ignored prefix: {value}")
            else:
                ignored_prefixes.add(value)

        if entry.get("category") not in IGNORED_CATEGORIES:
            errors.append(f"{prefix}.category must be one of {sorted(IGNORED_CATEGORIES)}")
        if not _is_non_empty_str(entry.get("reason")):
            errors.append(f"{prefix}.reason must be non-empty")

    for model_id in seen_ids:
        for ignored_prefix in ignored_prefixes:
            if model_id.startswith(ignored_prefix):
                errors.append(f"model {model_id} also matches ignored prefix {ignored_prefix}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", default=str(DEFAULT_CATALOG), help="catalog YAML path")
    args = parser.parse_args()

    path = Path(args.catalog)
    if not path.is_file():
        print(f"catalog not found: {path}", file=sys.stderr)
        return 2

    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    errors = validate_catalog(data)
    if errors:
        print(f"Catalog validation failed ({len(errors)} error(s)):", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    models = data["models"]
    llm_count = sum(1 for model in models if model["type"] == "llm")
    print(
        f"Catalog OK: {len(models)} models "
        f"({llm_count} llm, {len(models) - llm_count} embedding/rerank), "
        f"{len(data['ignored'])} ignored entries"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
