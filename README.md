# Tiangang AI — Dify Model Provider Plugin

A Dify Community plugin that brings Tiangang AI's frontier model lineup directly into your Dify workspace — no manual OpenAI endpoint configuration required.

## What is Tiangang AI?

Tiangang AI (天罡智算) is China's leading third-party AI industry platform, aggregating top-tier models from Kimi, DeepSeek, Alibaba Qwen, Zhipu GLM, and MiniMax on unified OpenAI-compatible endpoints.

## Supported Models

### Large Language Models (20)

| Model ID | Context | Vision | Function Calling |
|---|---|---|---|
| kimi-k3 | 1M | ✅ | ✅ |
| kimi-k3.1-pro | 1M | ✅ | ✅ |
| kimi-k3.1-pro-highspeed | 1M | ✅ | ✅ |
| kimi-k2.6 | 256K | ✅ | ✅ |
| deepseek-v4-pro | 1M | — | ✅ |
| deepseek-v4-pro-0813 | 1M | — | ✅ |
| deepseek-v4-flash | 1M | — | ✅ |
| deepseek-v4-flash-0731 | 1M | — | ✅ |
| deepseek-v4.1-flash | 1M | ✅ | ✅ |
| deepseek-v4.1-flash-1017 | 1M | ✅ | ✅ |
| qwen4-max | 1M | ✅ | ✅ |
| qwen3.8-max | 1M | ✅ | ✅ |
| qwen3.8-27b | 1M | ✅ | ✅ |
| qwen3.7-max | 1M | ✅ | ✅ |
| qwen3.7-plus | 1M | ✅ | ✅ |
| glm-5.4 | 1M | ✅ | ✅ |
| glm-5.3 | 1M | — | ✅ |
| glm-5.3-flash | 1M | ✅ | ✅ |
| glm-5.2 | 1M | — | ✅ |
| minimax-m2.5 | 1M | — | ✅ |

### Embedding

| Model ID | Context |
|---|---|
| qwen3.7-text-embedding | 128K |

### Rerank

| Model ID | Context |
|---|---|
| qwen3-rerank | 30K |

## API Endpoints

Tiangang AI offers two products — choose the one you subscribed to:

| Product | Base URL |
|---|---|
| **Token API** (pay-per-call) | `https://api.tiangangaitp.com/v1` |
| **Token Plan** (subscription) | `https://token-plan.tiangangaitp.com/v1` |

## Configuration

1. Install this plugin in Dify Marketplace.
2. Go to **Settings → Model Providers → Tiangang AI**.
3. Click **Add Model** for each credential set.
4. Paste your **API Key** and confirm the **Base URL** matches your product (Token API vs Token Plan).
5. Click **Save** — the plugin will validate your credentials automatically.
6. Pre-configured models will appear in the model selector across Dify (chat, agent, knowledge, etc.).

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

# Live API tests (requires TIANGANG_API_KEY)
python3 -m unittest discover -s tests -p "test_live_api.py" -v

# Compare the live model list with the catalog
python3 scripts/check_model_drift.py

# Build dist/tiangang-ai-<version>.difypkg
./scripts/package.sh
```

```
manifest.yaml       Plugin manifest (package root)
provider/           Provider definition, credential schema and validation
models/             LLM, text-embedding and rerank declarations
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

**Medium** — This plugin handles user-provided content (prompts, images, documents) and forwards it to Tiangang's API endpoints for inference. It does not execute arbitrary code or access the local filesystem beyond plugin runtime requirements. Vision-capable models accept user-uploaded images, which are transmitted to Tiangang for processing.

## Supported Dify Version

- Minimum Dify version: **1.0.0**
- Plugin runner: Python 3.12

## License

MIT
