# Privacy Policy — Tiangang AI Dify Plugin

**Last updated: 2026-12-17**

## What this plugin does

The Tiangang AI plugin connects your Dify workspace to Tiangang's model inference APIs. It acts as an OpenAI-compatible adapter: Dify sends requests to the plugin, the plugin forwards them to Tiangang's endpoints, and responses flow back to Dify.

## Data collected and stored by this plugin

### On the plugin side (inside Dify)

The plugin itself **does not persistently store any user data**. At runtime:

- **API Key**: Stored securely by Dify's credential management system. The plugin receives it in memory for each API call and never logs, writes, or caches it.
- **Request/response data**: Flows through the plugin in memory during a live API call. Nothing is written to disk.
- **No telemetry, no analytics, no tracking** of any kind.

### Sent to third parties

All user content (prompts, conversation history, images uploaded to vision models) is transmitted over HTTPS to Tiangang's inference API endpoints:

- `https://api.tiangangaitp.com/v1` (Token API)
- `https://token-plan.tiangangaitp.com/v1` (Token Plan)

These are the only external endpoints the plugin communicates with.

## Retries and fallback

If you configure `max_retries` or a `fallback_model`, the plugin may resend the
same request (including prompt content and images) after a transient failure.
Retries use the same Tiangang endpoint; fallback uses another Tiangang model on
that same endpoint. No other host receives the request. The plugin does not
store retry counters, prompts or responses.

## What this plugin does NOT do

- ❌ Does not collect, log, or exfiltrate data beyond what is necessary for model inference
- ❌ Does not access or scan the Dify workspace filesystem
- ❌ Does not execute user-controlled code, shell commands, or SQL
- ❌ Does not make arbitrary network requests
- ❌ Does not bundle or invoke any remote executable

## Vision / Multimodal models

Models with vision capability (kimi-k3, kimi-k3.1-pro, kimi-k2.6, deepseek-v4.1-flash, deepseek-v4.1-flash-1017, deepseek-v4.1-flash-1214, glm-5.3-flash) accept user-uploaded images as part of the chat message. These images are forwarded to Tiangang's API as base64 or URL data, exactly as Dify provides them. The plugin does not modify, compress, or store them.

## Contact

For privacy-related questions, contact: support@fanshuic.com
