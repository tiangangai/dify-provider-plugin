# Changelog

All notable changes to the Dify plugin are documented here.

## 0.1.0 — 2026-12-10

Initial release.

- 20 pre-configured LLMs: Kimi K3 / K3.1 Pro / K3.1 Pro Highspeed / K2.6,
  DeepSeek V4 Pro / V4 Flash / V4.1 Flash / V4.1 Flash 1017,
  Qwen4 Max / Qwen3.8 Max / Qwen3.8 27B / Qwen3.7 Max / Qwen3.7 Plus,
  GLM 5.4 / 5.3 / 5.3 Flash / 5.2, MiniMax M2.5.
- Text Embedding: `qwen3.7-text-embedding` (128K).
- Rerank: `qwen3-rerank` (30K).
- Token API and Token Plan endpoints.
- Custom model IDs for models released after this version.
- Credential validation against `qwen3.8-27b` with `minimax-m2.5` fallback.
