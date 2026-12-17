# Plugin Submission

## Plugin information

- **Author**: tiangangai (verified company GitHub organization of Shanghai Fanshu Zhisuan Computing Technology Co., Ltd., corporate contact email support@fanshuic.com)
- **Plugin name**: tiangang-ai
- **Version**: 0.1.0
- **Source repository**: https://github.com/tiangangai/dify-provider-plugin
- **Contact**: support@fanshuic.com

## Submission type

- [x] New plugin
- [ ] Version update

## What changed

Initial release of the Tiangang AI model provider plugin.

Tiangang AI is an OpenAI-compatible model aggregation platform. This plugin
registers it as a Dify model provider with one model type:

- 14 pre-configured open-weight LLMs from Kimi, DeepSeek, Qwen, GLM and MiniMax

Only models with publicly available weights are included in v0.1.0. No
closed-source models are listed.

Model IDs: `kimi-k3`, `kimi-k3.1-pro`, `kimi-k2.6`, `deepseek-v4-pro`,
`deepseek-v4-pro-0813`, `deepseek-v4-flash`, `deepseek-v4-flash-0731`,
`deepseek-v4.1-flash`, `deepseek-v4.1-flash-1017`, `qwen3.8-27b`, `glm-5.3`,
`glm-5.3-flash`, `glm-5.2`, `minimax-m2.5`.

Users add a Tiangang API key and pick a base URL (Token API pay-per-call or Token
Plan subscription). The 14 models then appear in chat, agent and workflow model
pickers. Capabilities (tool calls, vision, context size) are declared per model
and were verified with live API calls rather than copied from marketing pages. A
customizable-model path lets users add model IDs released after this version
without waiting for a plugin update. All 14 models are available through Token
API; Token Plan currently serves only `glm-5.3`, `minimax-m2.5`, `kimi-k3.1-pro`,
`deepseek-v4.1-flash-1017` and `qwen3.8-27b`.

## Beyond request forwarding (curation policy §4)

This plugin adds model-aware routing and resilience; it is not a bare
OpenAI-compatible forwarder.

- **Routing — per-model fallback.** Every predefined model exposes an optional
  `fallback_model` parameter. If the primary model fails before producing any
  output (HTTP 404, 429, 5xx, a connection error, or Token Plan's "not included
  in your Token Plan subscription" 401), the plugin retries the same request on
  the fallback model after the primary retries are used up. The fallback is used
  only if it supports the current request: tool calling when tools are present,
  vision when messages include images, and enough context length. The settings
  are implemented in `models/llm/llm.py` (`_candidate_routes`, `_fallback_route`,
  `_invoke_blocking`, `_invoke_stream`) and `models/llm/recovery.py`.
- **Resilience — bounded retries with backoff.** Every model also exposes
  `max_retries` (0–3, default 2). Before output, HTTP 429, 500, 502, 503, 504 and
  connection failures are retried on the same model with 0.5 s / 1 s / 2 s
  backoff and a 20 s wait budget. 400, 401, 402, 403, 413, 422 and read timeouts
  are not retried. The fallback model gets the same retry budget after the
  primary is exhausted.
- **Streaming safety.** Once any streaming chunk has been delivered, the plugin
  never retries or falls back, so output is not duplicated.
- **Dify-only parameters.** `fallback_model` and `max_retries` are listed in
  Dify's model parameter form and stripped from the request sent to Tiangang.
  They are declared on all 14 predefined models.

Service-side context (not implemented by this plugin): Tiangang's platform
provides unified access to its model lineup and Token Plan monthly quotas,
usage statistics and team controls in its Workbench. The capabilities claimed
above are implemented in this plugin.

## Third-party models: source availability and authorization

The catalog includes third-party models from Moonshot Kimi, DeepSeek, Alibaba
Qwen, Zhipu GLM and MiniMax. All 14 models have publicly downloadable weights
under their respective upstream licenses; **no closed-source models are listed
in v0.1.0**. The per-model license table is in
[`docs/MODEL_LICENSES.md`](https://github.com/tiangangai/dify-provider-plugin/blob/main/docs/MODEL_LICENSES.md).

All inference traffic goes **only** to Tiangang's own endpoints
(`api.tiangangaitp.com`, `token-plan.tiangangaitp.com`), where Tiangang serves
these models under its own supplier relationships with the upstream providers
and/or their authorized distributors. The plugin never connects to upstream
vendors directly, contains no vendor model weights or code, and end users
authenticate with their own Tiangang key.

- Model licenses, supplier relationships and reviewer evidence: see
  [`docs/MODEL_LICENSES.md`](https://github.com/tiangangai/dify-provider-plugin/blob/main/docs/MODEL_LICENSES.md)
  in the source repository.
- Official catalog pages:
  - https://www.tiangangaitp.com/ (platform model showcase)
  - https://www.tiangangaitp.com/activity/token-plan (Token Plan model list)
  - https://docs.tiangangaitp.com/market/ (API and model documentation)
- Redacted supplier/distribution agreements or a written authorization
  attestation can be provided to reviewers privately via
  support@fanshuic.com.
- Upstream model names are used solely to identify the routed model
  (nominative/interoperability use); trademarks belong to their owners.

## Submitting entity

This submission is made by **Shanghai Fanshu Zhisuan Computing Technology Co.,
Ltd.**, operator of the Tiangang AI platform (the registered Chinese legal name
is listed in `docs/MODEL_LICENSES.md`), through its organization account
`tiangangai` (corporate email domain @fanshuic.com on all committers,
enterprise GitHub). Company verification: Unified Social Credit Code
91310120MAD9L6PX9D; Shanghai ICP filing No. 2024081915-1 for tiangangaitp.com.
The GitHub organization is verified by GitHub for the domains
`tiangangaitp.com` (profile website) and `fanshuic.com` (profile email).
Future versions will be submitted from the same organization.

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

Outbound network access is limited to two fixed HTTPS hosts, both declared in
`manifest.yaml` under `network.domains`:

- `api.tiangangaitp.com`
- `token-plan.tiangangaitp.com`

The plugin does not execute commands or code, does not run SQL, does not access
the filesystem, does not read arbitrary user-provided URLs, and does not proxy or
crawl.

User content is forwarded unchanged to Tiangang's inference API over HTTPS:
prompts, conversation history and images uploaded to vision-capable models.
Nothing is persisted, logged or cached by the plugin. The API key is held in
memory for the duration of a call and never written to disk.

When `max_retries` or `fallback_model` are configured, a failed request may be
sent again to the same Tiangang endpoint (another model on that endpoint for a
fallback). No other host receives it. The plugin logs only the model name and a
capability/retry reason; it does not log prompts, responses or credentials.

Tool-call support is limited to translating tool definitions and tool call
results between Dify and the upstream API. The plugin never executes a tool
itself.

## Local validation

Package build:

```bash
dify plugin package . -o dist/tiangang-ai-0.1.0.difypkg
```

Marketplace package validation (dify-marketplace-toolkit @ main, 2026-12-17):

```bash
python3 validator/validate-difypkg.py dist/tiangang-ai-0.1.0.difypkg \
  --output-dir ./validation-report \
  --pr-body-file .github/marketplace/pr-body-0.1.0.md
```

Result: **0 blocking failures**. All blocking checks pass:

| Check | Result |
|---|---|
| `package_contents` | PASS |
| `package_secrets` | PASS |
| `package_binaries` | PASS |
| `manifest_metadata` | PASS |
| `readme_metadata` | PASS |
| `package_dependencies` | PASS |
| `python_compile` | PASS |
| `sensitive_capabilities` | PASS (signals disclosed, see notes) |

Four warning categories remain and are explained in Reviewer notes:
`python_safety`, `access_domains`, `dependency_vulnerabilities`,
`sensitive_capabilities`.

Plugin test suite (static, unit and catalog consistency, Python 3.12):

```bash
TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests
```

Result: 66 tests, OK (14 skipped; skipped cases require a live API key, Token
Plan key, network, or a prebuilt package).

## Reviewer notes

**Dify Community Edition 1.20.0 tested; Dify Cloud not tested.** The final
v0.1.0 package was installed from a local file in a self-hosted Dify Community
Edition 1.20.0 workspace and verified end to end: credential validation
succeeded, 14 predefined LLM models loaded (with no Embedding/Rerank entries),
chat via the web app worked (DeepSeek V4.1 Flash and Kimi K3), vision worked
(Kimi K3 with an uploaded image), and Agent function calling worked (Kimi K3.1
Pro with the built-in Current Time tool; the tool was invoked and returned the
current time). A Token Plan credential was also configured with the Token Plan
base URL, and all five Token Plan models replied correctly through the web app.
The fallback/retry build was then installed and the fallback path was exercised
in the same workspace: the Token Plan credential was set as default, the
Chatbot model was set to `kimi-k3` (not included in Token Plan) with
`fallback_model=kimi-k3.1-pro` and `max_retries=0` in Model Settings, and
Debug & Preview returned `ok`. The Dify Model Settings UI shows both the
Fallback model and Max retries parameters. The app was restored to its previous
model and the default credential to Token API afterward.
Dify Cloud was not exercised because the plugin is not published yet. If a Cloud
check is required before approval, please say so and I will run it and report
back.

**Live API validation.** With a Tiangang Token API key, the live test module
passed against the upstream endpoints: all 14 catalog models are present; chat
and streaming worked; tool calling, vision and parameter forwarding worked;
invalid-key/model handling worked; and a per-model smoke test passed for all 14
models. With a Token Plan key, the five models that Token Plan serves
(`glm-5.3`, `minimax-m2.5`, `kimi-k3.1-pro`, `deepseek-v4.1-flash-1017`,
`qwen3.8-27b`) passed the plan chat checks; the other nine catalog models
returned 401 "not included in your Token Plan subscription". The public Token
Plan `/v1/models` list is broader than a subscription's entitlements, so the
model catalog follows the published Token Plan model list and marks only those
five for `token-plan`. The live suite now also covers the fallback path: a
`kimi-k3` request on Token Plan with `fallback_model=kimi-k3.1-pro` succeeds in
both non-streaming and streaming mode and returns `kimi-k3.1-pro` as the result
model; the same request without a fallback raises the Token Plan 401.

**`sensitive_capabilities` / `python_safety` warnings.** The flagged
`requests.post` sites are the two credential-validation calls in
`provider/tiangang.py`; the URL is built from the user's Base URL field, which is
constrained by the form default and help text to the two declared Tiangang hosts.
The remaining safety findings are heuristics on methods that return a credentials
dictionary, for example `_augment_credentials`, which merges `mode`,
`context_size` and capability flags derived from each model's declared features
into the incoming credentials before calling the OpenAI-compatible base class.
No credential value is logged, serialized or written to disk anywhere in the
plugin. The new routing helpers return credential dictionaries by design (for
the selected model) but those values are used only in memory for the immediate
request and are not serialized or logged.

**`access_domains` warning.** Two of the outbound call sites build their URL from
the user-supplied base URL at runtime, so static analysis can only extract one of
the two hosts. Both hosts are declared in `network.domains` and listed above.

**`dependency_vulnerabilities` warning.** `dify-plugin` is pinned to the `0.10.x`
minor range (`dify-plugin>=0.10.0,<0.11.0`) instead of an exact version so that
patch fixes can be picked up without a plugin release. This is the only runtime
dependency.

**No breaking changes.** This is the first release.
