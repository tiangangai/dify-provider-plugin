# Model catalog

Single source of truth for the Tiangang MaaS models exposed by this plugin.
The current plugin release publishes only LLM models whose weights are publicly
available; closed-source models must not be added to the active `models` list.

```
model-catalog/
├── models.yaml   # curated models + intentionally ignored live IDs
└── schema.json   # JSON Schema for editors/tooling
```

## Files

- `models.yaml` — every model the integrations may expose, plus an `ignored`
  list for live IDs that are intentionally not exposed (video/image/TTS models,
  known-broken IDs).
- `schema.json` — field definitions for editor completion and external tooling.
  The Python validator in `scripts/validate_model_catalog.py` enforces the same
  constraints at CI time.

## Model fields

| Field | Meaning |
|---|---|
| `id` | Exact model ID sent to the API |
| `type` | `llm` in the current release (schema also reserves `text-embedding` / `rerank`) |
| `label.en_US` / `label.zh_Hans` | Display names |
| `context_size` | Context window from the vendor's official documentation |
| `features` | `tool-call`, `vision`; must be empty for embedding/rerank |
| `endpoints` | `token-api`, `token-plan` (only the endpoints that actually serve it) |
| `status` | `active` or `deprecated` |
| `verified_at` | Last date the model was verified with a real API call |
| `source` | Optional vendor documentation URL |
| `notes` | Optional caveats (for example, minimum image size) |

The public Token Plan `/v1/models` endpoint is not subscription-scoped: it
returns models that any Token Plan tier may serve. `endpoints` in this catalog
follows the product's published Token Plan model list, so only the five models
currently offered by Token Plan are marked with `token-plan`.

## Adding a model

1. Verify with real API calls: basic chat, `tool_calls`, and vision when claimed.
   Do not copy capability claims from marketing pages.
2. Take `context_size` from the vendor's official API documentation. If it is
   not documented, ask the product owner instead of guessing.
3. Add the entry to `models.yaml` with the correct `endpoints`.
4. Add the plugin declaration under `models/<type>/` and update `_position.yaml`.
5. Update both plugin READMEs and `tests/helpers.py`.
6. Run:
   ```bash
   python3 scripts/validate_model_catalog.py
   TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests -v
   ```
7. If the model is live but intentionally not exposed, add it to `ignored`
   with a category and reason.

## Ignored entries

`ignored` accepts either an exact `id` or a `prefix`. Prefixes are useful for
model families that add versions frequently:

```yaml
ignored:
  - id: kimi-k2.7-code
    category: llm-unavailable
    reason: "Listed in /v1/models but chat returns 404."
  - prefix: doubao-seedance-
    category: video
    reason: "Video generation models."
```

## Drift check

`scripts/check_model_drift.py` compares both live `/v1/models` endpoints with
this catalog:

```bash
python3 scripts/check_model_drift.py
```

The scheduled GitHub Actions workflow (`.github/workflows/model-drift.yml`) runs
this daily and opens or updates a tracking issue when something changes.
