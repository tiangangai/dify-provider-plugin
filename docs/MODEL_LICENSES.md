# Third-Party Model Supply & Authorization

This document explains the provenance and authorization of the third-party models
listed in this plugin, as required for Dify Marketplace review. v0.1.0 includes
**only models with publicly available weights**; no closed-source models are
listed.

## Submitting entity

- **Registered legal entity**: 上海梵数智算算力科技有限公司
  (Shanghai Fanshu Zhisuan Computing Technology Co., Ltd.)
- **Brand / platform**: 天罡智算 (Tiangang AI) — https://www.tiangangaitp.com
- **Unified Social Credit Code**: 91310120MAD9L6PX9D
- **ICP filing**: 沪ICP备2024081915号-1
- **Contact**: support@fanshuic.com

## Summary

Tiangang AI is a commercial model aggregation platform operated by
上海梵数智算算力科技有限公司. Every model exposed by this plugin is served
**exclusively through Tiangang's own API endpoints** under Tiangang's commercial
supplier relationships with the upstream model providers and/or their authorized
distributors. The plugin does not connect to any upstream provider directly, and
users do not need (and cannot use) keys from the original vendors through this
plugin. No model weights, binaries or vendor SDKs are redistributed by the
plugin.

Authorization chain:

```
Upstream model provider          Tiangang AI platform              This plugin / Dify user
(Moonshot Kimi, DeepSeek,    ->   authorized model supply /     ->  OpenAI-compatible call
 Alibaba Qwen, Zhipu GLM,         aggregation and API gateway      with the user's own
 MiniMax)                         (agreements on file)             Tiangang API key
```

- **Supply**: Tiangang obtains access to each third-party model through its own
  supplier relationships — direct agreements with the upstream provider or
  through an authorized distributor — and is responsible for ensuring the model
  is authorized for offer through its platform. Requests are authenticated,
  billed and rate-limited under the user's own Tiangang subscription (Token API
  or Token Plan). Tiangang does not scrape, mirror or proxy any vendor's
  consumer service.
- **Third-party models and source availability**: Third-party models are
  referenced and routed by model name and ID only; the plugin contains no vendor
  model weights, model code or other vendor assets. Every model in v0.1.0 has
  publicly downloadable weights under the license listed below. No closed-source
  models are included in this release.
- **Trademarks**: model names (Kimi, DeepSeek, Qwen, GLM, MiniMax) belong to their
  respective owners and are used here only to identify the routed model, as
  permitted for interoperability. Tiangang AI is our own trademark.
- **Data flow**: user prompts/files go only to `api.tiangangaitp.com` /
  `token-plan.tiangangaitp.com` (see `PRIVACY.md` and `manifest.yaml`
  `network.domains`). No traffic reaches upstream vendors except through
  Tiangang's platform.

## Model families included in v0.1.0

| Family | Upstream owner | Models in this plugin | Delivery channel |
|---|---|---|---|
| Kimi | Moonshot AI | kimi-k3, kimi-k3.1-pro, kimi-k2.6 | Tiangang API |
| DeepSeek | DeepSeek / 深度求索 | deepseek-v4-pro(-0813), deepseek-v4-flash(-0731), deepseek-v4.1-flash(-1017) | Tiangang API |
| Qwen | Alibaba Cloud | qwen3.8-27b | Tiangang API |
| GLM | Zhipu AI | glm-5.3, glm-5.3-flash, glm-5.2 | Tiangang API |
| MiniMax | MiniMax | minimax-m2.5 | Tiangang API |

Token Plan currently serves only `glm-5.3`, `minimax-m2.5`, `kimi-k3.1-pro`,
`deepseek-v4.1-flash-1017` and `qwen3.8-27b`; all other listed models are
available through Token API only.

## Open-weight models in v0.1.0

All model IDs in v0.1.0 have publicly downloadable weights from the upstream
owner. Licenses vary and several are custom licenses rather than OSI-approved
licenses:

| Model ID(s) | Owner | License / note |
|---|---|---|
| `kimi-k3` | Moonshot AI | Kimi K3 License (open weights) |
| `kimi-k3.1-pro` | Moonshot AI | Kimi K3.1 Pro License |
| `kimi-k2.6` | Moonshot AI | open weights |
| `deepseek-v4-pro(-0813)`, `deepseek-v4-flash(-0731)`, `deepseek-v4.1-flash(-1017)` | DeepSeek | MIT |
| `qwen3.8-27b` | Alibaba Cloud | Apache 2.0 |
| `glm-5.3`, `glm-5.3-flash` | Zhipu AI | open weights (see model repos for license) |
| `glm-5.2` | Zhipu AI | MIT |
| `minimax-m2.5` | MiniMax | MiniMax Model License (modified MIT) |

## Official catalog pages

- Platform and model showcase (homepage): https://www.tiangangaitp.com/
- Token Plan supported model list: https://www.tiangangaitp.com/activity/token-plan
- API and model documentation hub (Token Factory): https://docs.tiangangaitp.com/market/
- Chat completions endpoint and model documentation:
  https://docs.tiangangaitp.com/market/api/OpenAI/Chat/index

## Evidence available to reviewers on request

1. Supplier/distribution agreements between Tiangang and each upstream provider
   (or their authorized distributor). Names and terms are confidential; redacted
   copies or a written authorization attestation can be provided to
   Dify/LangGenius reviewers through the contact address below.
2. Public catalog pages listed above, showing that the models are offered on the
   Tiangang platform.
3. Company identity verification: ICP filing 沪ICP备2024081915号-1 under
   上海梵数智算算力科技有限公司; GitHub organization `tiangangai` is verified
   by GitHub for the domains `tiangangaitp.com` (organization profile website)
   and `fanshuic.com` (organization profile contact email), and displays the
   GitHub "Verified" badge.

This document was provided by the company operating Tiangang AI. Before the
Marketplace submission is filed, business/legal at
上海梵数智算算力科技有限公司 confirms that the statements above accurately
describe the company's current supplier relationships.

Contact: support@fanshuic.com
