# Marketplace Submission Checklist — tiangang-ai 0.1.0

Status as of 2026-12-18: the package is built and passes all local Marketplace
validators. The legal entity and official catalog links in
[`docs/MODEL_LICENSES.md`](MODEL_LICENSES.md) are filled in, and the GitHub
organization `tiangangai` is verified for `tiangangaitp.com` and `fanshuic.com`.
v0.1.0 publishes **14 open-weight LLMs only** (no embedding/rerank, no
closed-source models).
The source changes are pushed to `tiangangai/dify-provider-plugin` and the
Marketplace PR was approved and merged on 2026-12-18 (merge commit
`c3bbeb91751f920fd0b588cb23c8b44b1eea77a2`):
https://github.com/langgenius/dify-plugins/pull/4308 . The listing is live at
https://marketplace.dify.ai/plugin/tiangangai/tiangang-ai . The remaining
checklist items are company-side legal sign-off and the optional Dify Cloud
test; Marketplace publication is complete. The approved review confirms the
plugin-level `fallback_model` routing and bounded `max_retries` address the
curation policy §4 hold.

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
      Token Plan with all five subscription models. On 2026-12-17 the fallback
      path was also tested in the Chatbot debug panel. Dify Cloud remains untested.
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
      - `models/llm/recovery.py` and `fallback_model` / `max_retries` parameter
        rules on all 14 models
- [x] Marketplace PR opened: https://github.com/langgenius/dify-plugins/pull/4308
      (head `tiangangai:tiangang-ai-0.1.0`, one file added). crazywoola approved
      the final head `afb5ae05` on 2026-12-18 and merged it as
      `c3bbeb91751f920fd0b588cb23c8b44b1eea77a2`; the plugin is listed at
      https://marketplace.dify.ai/plugin/tiangangai/tiangang-ai . The package
      file and PR body were updated on 2026-12-15 after the Dify Agent
      tool-calling fix, after the Token Plan correction, and on 2026-12-17
      with fallback/retry support.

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
| `TIANGANG_SKIP_NETWORK=1 python -m unittest discover -s tests` | 66 tests OK, 14 skipped (live API / prebuilt package) |
| Live Tiangang API tests (`TIANGANG_LIVE_MODELS=all TIANGANG_VISION_TEST=1`, both keys) | 14 tests OK; all 14 models smoke-tested; 5 Token Plan models tested; Token Plan entitlement fallback passed |
| Dify Community 1.20.0 end-to-end | install, credentials, 14 models, chat, vision, Agent tool call, Token Plan 5 models, fallback path passed |
| Governance tag check | tags in controlled vocabulary |
| Governance packaging rules | 0 blocking, 0 warning |
| Package contents | 29 files, 40.0 KB, no venv/caches/secrets/binaries |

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
- Source commits `b29be44`, `eb20609`, `bd0e3ac`, `4e16e98`, `689af57` and `96542ef`
  are pushed to `tiangangai/dify-provider-plugin` `main`
  (latest adds fallback_model, max_retries and their tests), followed by
  `5cb146f` (checklist update) and the post-merge status commit.
- Fork: https://github.com/tiangangai/dify-plugins (branch
  `tiangang-ai-0.1.0`); Marketplace PR:
  https://github.com/langgenius/dify-plugins/pull/4308 — **MERGED** on
  2026-12-18 by crazywoola (merge commit `c3bbeb9`).
- Marketplace listing (v0.1.0):
  https://marketplace.dify.ai/plugin/tiangangai/tiangang-ai
- The `v0.1.0` git tag was corrected to point to the final released source
  state (it previously pointed at the earlier 20-model/embedding draft).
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
