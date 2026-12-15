# Plugin Submission

## Plugin information

- **Author**: tiangangai
- **Plugin name**: tiangang-ai
- **Version**: 0.1.0
- **Source repository**: https://github.com/tiangangai/dify-provider-plugin
- **Contact**: support@tiangangaitp.com

## Submission type

- [x] New plugin
- [ ] Version update

## What changed

Initial release of the Tiangang AI model provider plugin.

Tiangang AI is an OpenAI-compatible model aggregation platform. This plugin
registers it as a Dify model provider with three model types:

- 20 pre-configured LLMs from Kimi, DeepSeek, Qwen, GLM and MiniMax
- `qwen3.7-text-embedding` for text embedding
- `qwen3-rerank` for rerank

Users add an API key and pick a base URL (Token API pay-per-call or Token Plan
subscription). The 22 models then appear in chat, agent, workflow and knowledge
base model pickers. Capabilities (tool calls, vision, context size) are declared
per model and were verified with live API calls rather than copied from marketing
pages. A customizable-model path lets users add model IDs released after this
version without waiting for a plugin update.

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
prompts and conversation history, images uploaded to vision-capable models, and
documents sent to embedding or rerank. Nothing is persisted, logged or cached by
the plugin. The API key is held in memory for the duration of a call and never
written to disk.

Tool-call support is limited to translating tool definitions and tool call
results between Dify and the upstream API. The plugin never executes a tool
itself.

## Local validation

Package build:

```bash
dify plugin package . -o dist/tiangang-ai-0.1.0.difypkg
```

Marketplace package validation:

```bash
python3 validator/validate-difypkg.py dist/tiangang-ai-0.1.0.difypkg \
  --output-dir ./validation-report
```

Result: 0 blocking failures. All blocking checks pass:

| Check | Result |
|---|---|
| `package_contents` | PASS |
| `package_secrets` | PASS |
| `package_binaries` | PASS |
| `manifest_metadata` | PASS |
| `readme_metadata` | PASS |
| `package_dependencies` | PASS |
| `python_compile` | PASS |

Three warning categories remain and are explained in Reviewer notes:
`python_safety`, `access_domains`, `dependency_vulnerabilities`.

Plugin test suite (static, unit and catalog consistency):

```bash
TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests -v
```

Result: 54 tests, OK (17 skipped; skipped cases require a live API key or a
prebuilt package).

## Reviewer notes

**Dify Cloud not yet tested.** The plugin was verified end to end on a
self-hosted Dify Community Edition 1.17.1 instance: installation from a local
`.difypkg`, credential validation, all 22 models listed, chat (streaming and
non-streaming), agent tool calls, and knowledge base embedding and rerank. Dify
Cloud was not exercised because the plugin is not published yet. If a Cloud check
is required before approval, please say so and I will run it and report back.

**`python_safety` warnings.** The five findings are heuristics on methods that
return a credentials dictionary, for example `_augment_credentials`, which merges
`mode` and `context_size` into the incoming credentials before calling the
OpenAI-compatible base class. No credential value is logged, serialized or
written to disk anywhere in the plugin.

**`access_domains` warning.** Two of the outbound call sites build their URL from
the user-supplied base URL at runtime, so static analysis can only extract one of
the two hosts. Both hosts are declared in `network.domains` and listed above.

**`dependency_vulnerabilities` warning.** `dify-plugin` is pinned to the `0.10.x`
minor range (`dify-plugin>=0.10.0,<0.11.0`) instead of an exact version so that
patch fixes can be picked up without a plugin release. This is the only runtime
dependency.

**No breaking changes.** This is the first release.
