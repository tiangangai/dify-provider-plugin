# Marketplace Submission Checklist — tiangang-ai 0.1.0

Status as of 2026-12-15: the package is built and passes all local Marketplace
validators. The legal entity and official catalog links in
[`docs/MODEL_LICENSES.md`](MODEL_LICENSES.md) are filled in, and the GitHub
organization `tiangangai` is verified for `tiangangaitp.com` and `fanshuic.com`.
v0.1.0 publishes **14 open-weight LLMs only** (no embedding/rerank, no
closed-source models).
The source changes are pushed to `tiangangai/dify-provider-plugin` and the
Marketplace PR is open: https://github.com/langgenius/dify-plugins/pull/4308 .
Remaining work is the internal legal sign-off and the Dify end-to-end re-test.

## 1. Before you submit (human actions)

- [ ] Confirm the submitting account is a member of the **company organization
      `tiangangai`** and that the commit email is a corporate address on
      `fanshuic.com` (the repository is currently configured with
      `luyulong@fanshuic.com`).
- [x] GitHub organization domain verification completed on 2026-12-15 for
      **both** `tiangangaitp.com` (profile website) and `fanshuic.com` (profile
      email); both domains report `isVerified: true` and the organization
      `isVerified` is `true`.
- [ ] Have business/legal at 上海梵数智算算力科技有限公司 sign off on
      [`docs/MODEL_LICENSES.md`](MODEL_LICENSES.md): confirm that the
      14-model license table, the supplier-relationship wording, and the ICP /
      company-identity details match the actual agreements with Moonshot,
      DeepSeek, Alibaba Cloud, Zhipu and MiniMax. Keep redacted agreement copies
      ready in case reviewers ask. (The legal entity name and catalog links are
      already filled from public sources; see section 7.)
- [ ] Optionally test on Dify Cloud once credentials allow; the PR body
      currently states Dify Cloud was not exercised and offers to run it if
      required.
- [x] Dify Community Edition 1.20.0 end-to-end test completed on 2026-12-15:
      local install, credential validation, 14 LLM entries, chat, vision
      (Kimi K3), Agent tool calling (Kimi K3.1 Pro + Current Time tool), and
      Token Plan with all five subscription models. Dify Cloud remains untested.
- [x] Commit and push the source repository changes to
      `tiangangai/dify-provider-plugin` `main`:
      - `manifest.yaml` (14 open-weight LLMs, LLM-only permissions, tags)
      - `provider/tiangang.yaml` (LLM-only model types and sources)
      - `models/llm/` (removed 6 models; `_position.yaml` now 14 entries)
      - removed `models/text_embedding/` and `models/rerank/`
      - `model-catalog/models.yaml` (14 active models; excluded IDs recorded in `ignored`)
      - `tests/` (expected sets and embedding/rerank tests updated)
      - `README.md`, `readme/README_zh_Hans.md`, `PRIVACY.md`, `CHANGELOG.md`
      - `.difyignore` (excludes `.venv*/`, `validation-report/`)
      - `.gitignore` (ignores local `.venv*/` and `validation-report/`)
      - `docs/MODEL_LICENSES.md` (new)
      - `docs/SUBMISSION_CHECKLIST.md` (new)
      - `.github/marketplace/pr-body-0.1.0.md` (updated)
- [x] Marketplace PR opened: https://github.com/langgenius/dify-plugins/pull/4308
      (head `tiangangai:tiangang-ai-0.1.0`, one file added). The first CI runs
      are in `action_required` state, awaiting maintainer approval of the
      first-time contributor's workflows. The package file and PR body were
      updated on 2026-12-15 after the Dify Agent tool-calling fix and again
      after the Token Plan endpoint metadata/documentation correction.

## 2. Rebuild the package (only if the source changed)

```bash
cd dify-provider-plugin
DIFY_CLI=../bin/dify ./scripts/package.sh
# Output: dist/tiangang-ai-0.1.0.difypkg
```

Check the archive has no caches/venvs/secrets:

```bash
unzip -l dist/tiangang-ai-0.1.0.difypkg | grep -E "venv|__pycache__|\.pyc|\.DS_Store|\.env|\.git/" || echo clean
```

## 3. Open the Marketplace PR

1. Fork `langgenius/dify-plugins` from the **tiangangai** organization (or with a
   member account whose commit email is the corporate one).
2. On a new branch, add exactly one file at:

   ```
   tiangangai/tiangang-ai/tiangang-ai-0.1.0.difypkg
   ```

3. Commit with the corporate email, push to your fork, and open a PR against
   `langgenius/dify-plugins:main`.
4. PR title suggestion: `feat: add Tiangang AI model provider plugin`
5. PR body: copy the entire content of
    `.github/marketplace/pr-body-0.1.0.md`.
    It already covers risk level (Medium), required checks, network domains,
    open-weight model provenance/licensing, and reviewer notes.

## 4. Local verification already done

| Check | Result |
|---|---|
| Official `validate-difypkg.py` (dify-marketplace-toolkit) | 0 blocking failures; 4 warning categories explained in PR body |
| `TIANGANG_SKIP_NETWORK=1 python -m unittest discover -s tests` | 51 tests OK, 13 skipped (live API / prebuilt package) |
| Live Tiangang API tests (`TIANGANG_LIVE_MODELS=all TIANGANG_VISION_TEST=1`, both keys) | 13 tests OK; all 14 models smoke-tested; 5 Token Plan models tested |
| Dify Community 1.20.0 end-to-end | install, credentials, 14 models, chat, vision, Agent tool call, Token Plan 5 models passed |
| Governance tag check | tags in controlled vocabulary |
| Governance packaging rules | 0 blocking, 0 warning |
| Package contents | 28 files, 24.3 KB, no venv/caches/secrets/binaries |

> Note: `validate-difypkg.py` is local-only; CI on the PR will additionally run
> PR-template checks, Marketplace duplicate-version checks, and install/upload
> tests.

## 5. After opening the PR

- Watch CI checks (pre-check-plugin, governance) on the PR.
- Reply to review comments directly in the PR thread; the Marketplace review
  feedback is posted there.
- Once approved, the plugin is listed on the Dify Marketplace.

## 6. Current local status

- `gh` is authenticated as `luyulongtg` (admin of `tiangangai`) using the
  workspace-local config directory `.gh-config`; the token has the scopes
  `admin:org`, `gist`, `repo`.
- Source commits `b29be44`, `eb20609`, `bd0e3ac`, `4e16e98` and `689af57` are
  pushed to `tiangangai/dify-provider-plugin` `main` (latest covers the Token
  Plan endpoint documentation/catalog correction).
- Fork: https://github.com/tiangangai/dify-plugins (branch
  `tiangang-ai-0.1.0`); Marketplace PR:
  https://github.com/langgenius/dify-plugins/pull/4308. The package file in the
  PR was updated to the fixed build and then to the Token Plan documentation
  build; PR CI will need re-approval.
- The built package lives at
  `dify-provider-plugin/dist/tiangang-ai-0.1.0.difypkg`.

## 7. Facts filled into MODEL_LICENSES.md

| Field | Value | Source |
|---|---|---|
| Registered legal entity | 上海梵数智算算力科技有限公司 | ICP filing record; Baidu Baike / Tianyancha company records |
| Unified Social Credit Code | 91310120MAD9L6PX9D | Tianyancha company record |
| ICP filing | 沪ICP备2024081915号-1 | ICP filing record for tiangangaitp.com |
| Platform / brand | 天罡智算 (Tiangang AI) | https://www.tiangangaitp.com |
| Model showcase | https://www.tiangangaitp.com/ | Official site |
| Token Plan model list | https://www.tiangangaitp.com/activity/token-plan | Official site |
| API/model docs hub | https://docs.tiangangaitp.com/market/ | Official docs |
| Published models (v0.1.0) | 14 open-weight LLMs (see README and MODEL_LICENSES.md) | Product owner confirmation, 2026-12-15 |
| Token Plan models | `glm-5.3`, `minimax-m2.5`, `kimi-k3.1-pro`, `deepseek-v4.1-flash-1017`, `qwen3.8-27b` | Token Plan page (all tiers) and live Token Plan key tests, 2026-12-15 |
| Excluded from v0.1.0 | `kimi-k3.1-pro-highspeed`, `qwen4-max`, `qwen3.8-max`, `qwen3.7-max`, `qwen3.7-plus`, `qwen3.7-text-embedding`, `qwen3-rerank`, `glm-5.4` | Closed-source/not in the confirmed open-weight list, 2026-12-15 |

Note: the legal entity and catalog links were verified against public records on
2026-12-15. The supplier-agreement wording remains a company attestation and
must be confirmed by the company's business/legal owner before the PR is filed.
