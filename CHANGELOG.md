# Changelog

All notable changes to the Dify plugin are documented here.

## 0.1.1 — 2026-12-24

- Fix model-drift checks: `/v1/models` now requires the Token API and Token Plan
  keys; the monitoring workflow reads both from GitHub Actions secrets.
- Re-verify Token Plan entitlements: among the plugin's 14 open-weight models,
  `kimi-k3.1-pro` and `deepseek-v4.1-flash-1214` are served by Token Plan.
  Other active models use Token API.
- Replace offlined `qwen3.8-27b` with `deepseek-v4.1-flash-1214` (tool calling,
  vision and 1M context verified).
- Add unit coverage for the drift authentication and missing-key failure path.

## 0.1.0 — 2026-12-15

Initial release.

- 14 pre-configured open-weight LLMs: Kimi K3 / K3.1 Pro / K2.6,
  DeepSeek V4 Pro / V4 Pro 0813 / V4 Flash / V4 Flash 0731 /
  V4.1 Flash / V4.1 Flash 1017, Qwen3.8 27B,
  GLM 5.3 / 5.3 Flash / 5.2, MiniMax M2.5.
- Only models with publicly available weights are included in this release;
  closed-source models are not listed.
- Predefined models expose their declared tool-calling and vision capabilities
  to Dify's OpenAI-compatible model base class.
- Optional per-model `fallback_model` and `max_retries` parameters: a compatible
  fallback is tried after the primary retries are exhausted; pre-output
  transient failures are retried with backoff; no retry or fallback is done
  after a stream has produced output.
- All 14 models are available via Token API; Token Plan currently serves five
  of them (glm-5.3, minimax-m2.5, kimi-k3.1-pro, deepseek-v4.1-flash-1017,
  qwen3.8-27b). Other models require Token API.
- Token API and Token Plan endpoints.
- Custom model IDs for models released after this version.
- Credential validation against `qwen3.8-27b` with `minimax-m2.5` fallback.
