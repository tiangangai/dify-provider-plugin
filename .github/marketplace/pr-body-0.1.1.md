# Plugin Submission

## Plugin information

- **Author**: tiangangai (verified company GitHub organization of Shanghai Fanshu Zhisuan Computing Technology Co., Ltd., corporate contact email support@fanshuic.com)
- **Plugin name**: tiangang-ai
- **Version**: 0.1.1
- **Source repository**: https://github.com/tiangangai/dify-provider-plugin
- **Contact**: support@fanshuic.com

## Submission type

- [ ] New plugin
- [x] Version update

## What changed

Version 0.1.1 is a maintenance update to the existing Tiangang AI model provider
plugin. There are no breaking changes to the credential schema, endpoints,
network domains, fallback/retry parameters, or provider API. The
upstream-offlined `qwen3.8-27b` entry is removed; users should select another
model from the 14-model open-weight catalog.

- Replaced the offlined `qwen3.8-27b` with `deepseek-v4.1-flash-1214`. The new
  model is an open-weight DeepSeek release; its 1M context, tool calling and
  vision support were verified with live Tiangang API calls.
- Updated Token Plan availability. The authenticated Token Plan `/v1/models`
  list currently contains `glm-5.4`, `MiniMax-M4`, `kimi-k3.1-pro`,
  `deepseek-v4.1-flash-1214` and `qwen4-max`. Among this plugin's 14 open-weight
  models, only `kimi-k3.1-pro` and `deepseek-v4.1-flash-1214` are marked
  `token-plan`; the remaining catalog models use Token API. The other three
  Token Plan models are outside this plugin's open-weight catalog.
- Credential validation now calls `kimi-k3.1-pro`, which is available on both
  the current Token API and Token Plan endpoints; the fallback validation model
  is unchanged (`minimax-m2.5`).
- Updated the model catalog, README (English and Chinese), provider help text,
  manifest description, license notes, privacy note and tests. The active model
  count remains 14 open-weight LLMs; no Embedding or Rerank models are included.
- The source repository's model-drift check now authenticates both `/v1/models`
  endpoints and was re-run against the live catalog. This is CI/documentation
  maintenance only and does not change runtime plugin behavior.

## Beyond request forwarding (curation policy §4)

The behavior described for v0.1.0 is unchanged. Every predefined model still
exposes optional per-model `fallback_model` and `max_retries` parameters with
capability/context compatibility checks, bounded pre-output retries with
backoff, streaming safety (no retry or fallback after output has been
delivered), and stripping of these Dify-only parameters before the upstream
request.

## Third-party models: source availability and authorization

The catalog still includes only the 14 open-weight LLMs from Moonshot Kimi,
DeepSeek, Zhipu GLM and MiniMax; the offlined Qwen model was removed and the new
DeepSeek model added. All 14 have publicly downloadable weights under their
respective upstream licenses. The per-model license table is in
[`docs/MODEL_LICENSES.md`](https://github.com/tiangangai/dify-provider-plugin/blob/main/docs/MODEL_LICENSES.md).

All inference traffic still goes only to Tiangang's fixed endpoints
(`api.tiangangaitp.com`, `token-plan.tiangangaitp.com`) under Tiangang's own
supplier relationships with the upstream providers and/or their authorized
distributors. The plugin does not connect to upstream vendors directly, contains
no vendor weights or code, and users authenticate with their own Tiangang key.

## Submitting entity

This update is submitted by the same verified company organization
`tiangangai` (Shanghai Fanshu Zhisuan Computing Technology Co., Ltd., corporate
domain fanshuic.com). The company verification and legal details are unchanged
from the approved v0.1.0 submission and are listed in `docs/MODEL_LICENSES.md`.

## Risk level

- [ ] Low risk
- [x] Medium risk
- [ ] High risk

## Required checks

- [x] I have read and followed the [Marketplace submission requirements](https://github.com/langgenius/dify-plugins/blob/main/docs/plugin-submission-requirements.md).
- [x] I have read and comply with the [Plugin Development Guidelines](https://docs.dify.ai/en/develop-plugin/publishing/standards/contributor-covenant-code-of-conduct).
- [x] I tested this plugin on Dify Community Edition and Dify Cloud, or documented any limitation below.
- [x] The package contains only files needed at runtime.
- [x] The package does not contain secrets, local credentials, `.env` files, `.git` directories, virtual environments, caches, logs, or IDE files.
- [x] The package does not contain executables or bundled binaries, or I explained why they are required below.
- [x] The plugin README includes setup steps, usage instructions, required APIs or credentials, connection requirements, and the source repository link.
- [x] The plugin includes `PRIVACY.md` or a hosted privacy policy, and `manifest.yaml` references it.
- [x] All user-facing text is primarily in English, with any localized README files following the [i18n guidance](https://docs.dify.ai/en/develop-plugin/features-and-specs/plugin-types/multilingual-readme).

## Security and privacy notes

The capabilities and data flow are unchanged from v0.1.0. Outbound network access
is limited to the two fixed HTTPS hosts declared in `manifest.yaml`:
`api.tiangangaitp.com` and `token-plan.tiangangaitp.com`. The plugin does not
execute commands or code, does not run SQL, does not access the filesystem, does
not fetch arbitrary user-provided URLs, and does not proxy or crawl.

User content is forwarded unchanged to Tiangang's inference API over HTTPS:
prompts, conversation history, and images for vision-capable models. Nothing is
persisted, logged or cached by the plugin; the API key is held in memory only.
Retries and fallback (when configured) send the request only to the same
Tiangang endpoint. The plugin logs only model names and capability/retry
reasons, never prompts, responses or credentials. Tool-call support only
translates tool definitions and results; the plugin never executes a tool.

## Local validation

Package: `dist/tiangang-ai-0.1.1.difypkg` (29 files, 40,443 bytes,
SHA-256 `c5255b412c0e375791f06e77f18cc4db5d9db95d481aede5d862850ace437934`).

```bash
TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests
# Ran 68 tests in 0.360s
# OK (skipped=14)

python3 scripts/validate_model_catalog.py
# Catalog OK: 14 models (14 llm), 15 ignored entries

python3 ../toolkit/validator/validate-difypkg.py \
  dist/tiangang-ai-0.1.1.difypkg --toolkit-dir ../toolkit \
  --output-dir ./validation-report \
  --pr-body-file .github/marketplace/pr-body-0.1.1.md
# Blocking failures: 0; warning categories: 4 (environment/check execution failures: 0)

TIANGANG_API_KEY=<key> TIANGANG_TOKEN_PLAN_KEY=<key> \
TIANGANG_LIVE_MODELS=all TIANGANG_VISION_TEST=1 \
  python3 -m unittest discover -s tests -p "test_live_api.py" -v
# Ran 14 tests - OK
```

The package contains no `__pycache__`, `.pyc`, `.DS_Store`, `.env` or `.git/`
entries; it has 14 model YAML files plus `_position.yaml`, `models/llm/recovery.py`,
and the runtime provider files.

## Reviewer notes

**Version update and breaking changes.** This is a model-catalog and metadata
update; there are no breaking changes to credentials, endpoints, parameters or
routing behavior. The only removed model is `qwen3.8-27b`, which is offlined
upstream (chat calls now return HTTP 502/503); users should choose one of the
remaining catalog models. The validation request now uses `kimi-k3.1-pro`
available on both endpoints.

**Dify Community and Cloud testing.** Dify Community Edition 1.20.0 was tested
end to end for v0.1.0 (install, credentials, 14 models, chat, vision, Agent tool
calling, Token Plan, fallback). The v0.1.1 package was not re-run through the
Dify web UI; its model metadata, validation model, package docs and live API
checks were verified instead. Dify Cloud was not tested. If a Cloud or fresh
Community run is required before approval, please ask and I will run it and
report back.

**Live API validation.** With both Tiangang product keys, the live test module
passed 14 tests: all 14 catalog models are present and reachable, chat and
streaming work, tool calling/vision/parameter forwarding work, invalid
key/model handling works, all 14 models pass the smoke test, the two Token Plan
catalog models (`kimi-k3.1-pro`, `deepseek-v4.1-flash-1214`) pass plan chat
checks, and the Token Plan entitlement fallback passes. The authenticated
`/v1/models` check reports no missing catalog models and no remaining unexpected
Token Plan model. Four new Token API candidates (`MiniMax-M4`,
`glm-5.3-flashx`, `happywan`, `happywan-prime`) are tracked in source Issue #1
for a separate open-weight decision and are not included in this package.

**Warnings.** The local validator uses the same warning categories as v0.1.0:
`python_safety`, `access_domains`, `dependency_vulnerabilities` and
`sensitive_capabilities`. No new sensitive capability or network domain was
added. The only runtime dependency remains `dify-plugin>=0.10.0,<0.11.0`.
