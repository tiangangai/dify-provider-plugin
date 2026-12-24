# Tiangang AI — Dify Model Provider Plugin

A Dify Community plugin that brings Tiangang AI's frontier model lineup directly into your Dify workspace — no manual OpenAI endpoint configuration required.

## What's new in 0.1.1

- Replaced the offlined `qwen3.8-27b` with `deepseek-v4.1-flash-1214`
  (1M context, tool calling, vision).
- Among the 14 catalog models, Token Plan currently serves `kimi-k3.1-pro`
  and `deepseek-v4.1-flash-1214`; the rest use Token API.
- Credential validation now uses `kimi-k3.1-pro`.

## What is Tiangang AI?

Tiangang AI is China's leading third-party AI industry platform, aggregating top-tier models from Kimi, DeepSeek, Alibaba Qwen, Zhipu GLM, and MiniMax on unified OpenAI-compatible endpoints.

## Supported Models

Only models with publicly available weights are included in this plugin.

### Open-Weight Large Language Models (14)

| Model ID | Context | Vision | Function Calling | Token Plan |
|---|---|---|---|---|
| kimi-k3 | 1M | ✅ | ✅ | — |
| kimi-k3.1-pro | 1M | ✅ | ✅ | ✅ |
| kimi-k2.6 | 256K | ✅ | ✅ | — |
| deepseek-v4-pro | 1M | — | ✅ | — |
| deepseek-v4-pro-0813 | 1M | — | ✅ | — |
| deepseek-v4-flash | 1M | — | ✅ | — |
| deepseek-v4-flash-0731 | 1M | — | ✅ | — |
| deepseek-v4.1-flash | 1M | ✅ | ✅ | — |
| deepseek-v4.1-flash-1017 | 1M | ✅ | ✅ | — |
| deepseek-v4.1-flash-1214 | 1M | ✅ | ✅ | ✅ |
| glm-5.3 | 1M | — | ✅ | — |
| glm-5.3-flash | 1M | ✅ | ✅ | — |
| glm-5.2 | 1M | — | ✅ | — |
| minimax-m2.5 | 1M | — | ✅ | — |

## API Endpoints

Tiangang AI offers two products — choose the one you subscribed to:

| Product | Base URL |
|---|---|
| **Token API** (pay-per-call) | `https://api.tiangangaitp.com/v1` |
| **Token Plan** (subscription) | `https://token-plan.tiangangaitp.com/v1` |

As of 2026-12-24, Token Plan includes `glm-5.4`, `MiniMax-M4`, `kimi-k3.1-pro`,
`deepseek-v4.1-flash-1214` and `qwen4-max`. Among the 14 open-weight models in
this plugin, only `kimi-k3.1-pro` and `deepseek-v4.1-flash-1214` are available
through Token Plan; the rest require Token API. The other three Token Plan
models are outside this plugin's open-weight catalog.

## Fallback and retries

Every predefined model accepts two optional parameters in Dify's model settings:

- **Fallback model** (`fallback_model`) — another Tiangang model ID. If the
  selected model fails before it produces any output, the plugin retries the
  request on the fallback model. Fallback uses the same API key and Base URL.
- **Max retries** (`max_retries`) — 0–3, default 2. Retries the same model after
  HTTP 429, 500, 502, 503, 504 or a connection failure, with a 0.5 s / 1 s / 2 s
  backoff. The same limit applies to the fallback model after the primary model
  is exhausted.

Before switching models, the plugin checks that the fallback supports the
request: tool calling when tools are present, image input when the messages
contain images, and enough context length for the prompt (plus `max_tokens`
when supplied). Unknown or incompatible fallback models are skipped with a
warning.

HTTP 404 and the Token Plan "not included in your Token Plan subscription" 401
go straight to the fallback model without retrying the primary model. Requests
are not retried after HTTP 400, 401, 402, 403, 413, 422 or a read timeout.
Once a streaming response has produced any chunk, neither retrying nor fallback
is attempted, so output is never duplicated. These two settings are handled by
the plugin and are not forwarded to the Tiangang API.

## Configuration

1. Install this plugin in Dify Marketplace.
2. Go to **Settings → Model Providers → Tiangang AI**.
3. Click **Add Model** for each credential set.
4. Paste your **API Key** and confirm the **Base URL** matches your product (Token API vs Token Plan).
5. Click **Save** — the plugin will validate your credentials automatically.
6. Pre-configured models will appear in the model selector across Dify (chat, agent, workflow, etc.).
   Open **Model Settings** to set the optional Fallback model and Max retries parameters.

## Getting an API Key

1. Register at [tiangangaitp.com](https://tiangangaitp.com).
2. Subscribe to a product in **Products → Token API** (pay-per-call) or **Products → Token Plan** (subscription).
3. Go to **Workbench → API Keys** → **Create API Key**.
4. Copy the key and use it in Dify.

## Privacy & Data

See [PRIVACY.md](./PRIVACY.md).

## Source Code

This plugin is open source:
https://github.com/tiangangai/dify-provider-plugin

## Development

The repository root is the plugin package root (`manifest.yaml` lives here).

```bash
pip install -r requirements.txt

# Validate the model catalog
python3 scripts/validate_model_catalog.py

# Static and unit tests (no network, no API key)
TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests -v

# Live API tests (requires TIANGANG_API_KEY; Token Plan tests also need TIANGANG_TOKEN_PLAN_KEY)
TIANGANG_API_KEY=your-api-key TIANGANG_TOKEN_PLAN_KEY=your-token-plan-key \
  python3 -m unittest discover -s tests -p "test_live_api.py" -v

# Compare the live model lists with the catalog (both /v1/models endpoints require keys)
TIANGANG_API_KEY=your-api-key TIANGANG_TOKEN_PLAN_KEY=your-token-plan-key \
  python3 scripts/check_model_drift.py

# Build dist/tiangang-ai-<version>.difypkg
./scripts/package.sh
```

```
manifest.yaml       Plugin manifest (package root)
provider/           Provider definition, credential schema and validation
models/             LLM declarations
tests/              Static, unit, live API and catalog consistency tests
model-catalog/      Model metadata shared with the README tables and tests
scripts/            Catalog validation, drift check, packaging
docs/               Testing, model maintenance and release guides
```

## Network

This plugin makes outbound HTTPS requests only to:

- `api.tiangangaitp.com`
- `token-plan.tiangangaitp.com`

No other external endpoints are accessed.

## Risk Level

**Medium** — This plugin handles user-provided content (prompts, images) and forwards it to Tiangang's API endpoints for inference. It does not execute arbitrary code or access the local filesystem beyond plugin runtime requirements. Vision-capable models accept user-uploaded images, which are transmitted to Tiangang for processing.

## Supported Dify Version

- Minimum Dify version: **1.0.0**
- Plugin runner: Python 3.12

## License

MIT
