# AGENTS.md

Instructions for AI coding agents working in this repository.

## Repository layout

```
manifest.yaml     Dify plugin manifest — the repository root is the package root
provider/         Provider definition, credential schema, credential validation
models/           llm/ model declarations
tests/            Static, unit, live API and catalog consistency tests
model-catalog/    Model metadata shared with the README tables and tests
docs/             Testing, model maintenance and release guides
scripts/          Catalog validation, drift check, packaging helpers
```

The package is built from the repository root. Everything excluded by
`.difyignore` (tests, docs, scripts, model-catalog, CI) is repository metadata
and must not end up inside the package.

## Commands

```bash
# Install SDK
pip install -r requirements.txt

# Validate the model catalog
python3 scripts/validate_model_catalog.py

# Static + unit tests (no network)
TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests -v

# Full suite (live tests require TIANGANG_API_KEY)
python3 -m unittest discover -s tests -v

# Compare live model lists with the catalog
python3 scripts/check_model_drift.py

# Package
./scripts/package.sh
```

## Non-negotiable rules

1. **Never guess Dify schema.** Field names, enum values and file formats must
   be verified against the installed `dify_plugin` SDK or the plugin daemon
   source. Prior mistakes: `endpoint_url` vs `base_url`, `_position.yaml`
   format, `features` enums, model `mode`.
2. `provider_credential_schema` must keep the variable name `endpoint_url`.
   The OAICompat base class reads `credentials["endpoint_url"]` directly.
3. `_position.yaml` is a plain YAML list of model IDs, one per line, in display
   order. It is not a list of objects.
4. Every model YAML must match `AIModelEntity`; declared `features` must only
   use `tool-call` and `vision`.
   Only LLM models with publicly available weights are published in this plugin.
   Every model YAML must also include the `fallback_model` and `max_retries`
   parameter rules (ST-19).
5. When adding or removing a model, update all of:
   - `model-catalog/models.yaml`
   - `models/llm/<model>.yaml`
   - `models/llm/_position.yaml`
   - English and Chinese README model tables
   - `tests/helpers.py` expected model sets
   The catalog and plugin declarations are cross-checked by
   `tests/test_catalog.py`; CI fails if they diverge.
6. Never commit secrets, API keys, `.env` files, local absolute paths,
   `__pycache__`, `.DS_Store` or `.difypkg` artifacts.
7. Run the full static + unit suite before packaging. A package whose
   `manifest.yaml` or source differs from the repository must not be submitted.

## Packaging rules

- Run `./scripts/package.sh`; output goes to `dist/`.
- `.difyignore` excludes tests, caches, macOS metadata and build output.
- Verify the archive contains no `__pycache__`, `*.pyc`, `.DS_Store`, `.env`
  or `.git/` entries.
- The manifest must declare `privacy`, and `author` must not be `langgenius`.

## Model capability verification

Do not copy capability claims from marketing pages. Verify with real API calls:

- Function calling: send a tool definition and require `message.tool_calls`.
- Vision: send a small PNG via `image_url` and require HTTP 200.
- Context length: take it from the vendor's official API documentation; if it
  is not documented, ask the product owner instead of guessing.

See [docs/MODEL_MAINTENANCE.md](docs/MODEL_MAINTENANCE.md).
