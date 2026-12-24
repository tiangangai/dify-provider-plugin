#!/usr/bin/env python3
"""Compare the live Tiangang model lists with model-catalog/models.yaml."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
from pathlib import Path

import requests
import yaml

DEFAULT_CATALOG = Path(__file__).resolve().parents[1] / "model-catalog" / "models.yaml"
USER_AGENT = "tiangang-model-drift/1.0"


def fetch_models(base_url: str, timeout: int, api_key: str | None = None) -> set[str]:
    headers = {"User-Agent": USER_AGENT}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    response = requests.get(
        f"{base_url.rstrip('/')}/models",
        headers=headers,
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    return {item["id"] for item in payload.get("data", []) if item.get("id")}


def load_catalog(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def matches_ignored(model_id: str, ignored_ids: set[str], ignored_prefixes: set[str]) -> bool:
    return model_id in ignored_ids or any(model_id.startswith(prefix) for prefix in ignored_prefixes)


def build_report(data: dict, api_models: set[str], plan_models: set[str]) -> tuple[str, bool]:
    endpoints = data["endpoints"]
    models = data["models"]
    ignored = data["ignored"]

    active_models = [model for model in models if model.get("status") == "active"]
    catalog_ids = {model["id"] for model in models}
    ignored_ids = {entry["id"] for entry in ignored if "id" in entry}
    ignored_prefixes = {entry["prefix"] for entry in ignored if "prefix" in entry}

    known_ids = catalog_ids | ignored_ids
    new_api = {
        model_id
        for model_id in api_models
        if model_id not in known_ids
        and not any(model_id.startswith(prefix) for prefix in ignored_prefixes)
    }
    new_plan_only = {
        model_id
        for model_id in plan_models - api_models
        if model_id not in known_ids
        and not any(model_id.startswith(prefix) for prefix in ignored_prefixes)
    }
    missing_api = {model["id"] for model in active_models} - api_models
    missing_plan = {
        model["id"]
        for model in active_models
        if "token-plan" in model.get("endpoints", []) and model["id"] not in plan_models
    }
    # As of 2026-12-24 the authenticated Token Plan /models response is scoped
    # to the subscription. An active catalog model that appears there without
    # being marked token-plan is therefore drift too.
    unmarked_plan = {
        model["id"]
        for model in active_models
        if "token-plan" not in model.get("endpoints", []) and model["id"] in plan_models
    }

    generated_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Model drift report",
        "",
        f"- Generated: {generated_at}",
        f"- Token API: {len(api_models)} models (`{endpoints['token-api']}`)",
        f"- Token Plan: {len(plan_models)} models (`{endpoints['token-plan']}`; authenticated subscription list)",
        f"- Catalog: {len(active_models)} active models, {len(ignored)} ignored entries",
        "",
    ]

    def section(title: str, values: set[str], hint: str) -> None:
        lines.extend([f"## {title}", ""])
        if values:
            for value in sorted(values):
                lines.append(f"- `{value}` — {hint}")
        else:
            lines.append("_None_")
        lines.append("")

    section(
        "New on Token API",
        new_api,
        "not in the catalog or the ignored list; verify type/capabilities, then add it or mark it ignored",
    )
    section(
        "New only on Token Plan",
        new_plan_only,
        "not in the catalog; verify whether it should be exposed",
    )
    section(
        "Catalog models missing from Token API",
        missing_api,
        "check whether the model was renamed or removed upstream",
    )
    section(
        "Catalog models missing from Token Plan",
        missing_plan,
        "catalog declares Token Plan availability but the live list does not contain it",
    )
    section(
        "Catalog models in Token Plan but not marked token-plan",
        unmarked_plan,
        "add token-plan to the model endpoints after verifying chat access",
    )

    drift = bool(new_api or new_plan_only or missing_api or missing_plan or unmarked_plan)
    lines.extend(
        [
            "## Result",
            "",
            "Drift detected. Update the catalog and the affected integrations." if drift else "No drift detected.",
            "",
        ]
    )
    return "\n".join(lines), drift


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", default=str(DEFAULT_CATALOG), help="catalog YAML path")
    parser.add_argument("--report", help="write the markdown report to this path")
    parser.add_argument("--timeout", type=int, default=20, help="HTTP timeout in seconds")
    parser.add_argument(
        "--token-api-key",
        default=os.environ.get("TIANGANG_API_KEY"),
        help="Token API key for /v1/models (default: $TIANGANG_API_KEY)",
    )
    parser.add_argument(
        "--token-plan-key",
        default=os.environ.get("TIANGANG_TOKEN_PLAN_KEY"),
        help="Token Plan key for /v1/models (default: $TIANGANG_TOKEN_PLAN_KEY)",
    )
    parser.add_argument(
        "--fail-on-drift",
        action="store_true",
        help="exit with status 1 when drift is detected",
    )
    args = parser.parse_args()

    catalog_path = Path(args.catalog)
    if not catalog_path.is_file():
        print(f"catalog not found: {catalog_path}", file=sys.stderr)
        return 2

    api_key = (args.token_api_key or "").strip()
    plan_key = (args.token_plan_key or "").strip()
    if not api_key or not plan_key:
        missing = []
        if not api_key:
            missing.append("TIANGANG_API_KEY")
        if not plan_key:
            missing.append("TIANGANG_TOKEN_PLAN_KEY")
        message = "missing API key(s) for /v1/models: " + ", ".join(missing)
        print(message, file=sys.stderr)
        if args.report:
            Path(args.report).write_text(
                "# Model drift check failed\n\n"
                f"- Generated: {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n"
                f"- Error: `{message}`\n\n"
                "Both `/v1/models` endpoints require their product API key. "
                "Set `TIANGANG_API_KEY` and `TIANGANG_TOKEN_PLAN_KEY` "
                "(or pass `--token-api-key` / `--token-plan-key`).\n",
                encoding="utf-8",
            )
        return 2

    data = load_catalog(catalog_path)
    try:
        api_models = fetch_models(data["endpoints"]["token-api"], args.timeout, api_key)
        plan_models = fetch_models(data["endpoints"]["token-plan"], args.timeout, plan_key)
    except (requests.RequestException, ValueError) as error:
        message = f"failed to fetch live model lists: {error}"
        print(message, file=sys.stderr)
        if args.report:
            Path(args.report).write_text(
                "# Model drift check failed\n\n"
                f"- Generated: {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n"
                f"- Error: `{error}`\n\n"
                "The live `/v1/models` endpoints could not be reached or parsed. "
                "Check network access and the endpoint configuration.\n",
                encoding="utf-8",
            )
        return 2

    report, drift = build_report(data, api_models, plan_models)
    print(report)
    if args.report:
        Path(args.report).write_text(report, encoding="utf-8")

    if drift and args.fail_on_drift:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
