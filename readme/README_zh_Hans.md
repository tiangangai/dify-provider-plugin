# 天罡智算 — Dify 模型供应商插件

让天罡智算的前沿模型阵容直接出现在您的 Dify 工作区里——无需手动配置通用 OpenAI 端点。

## 0.1.1 新变化

- 下线 `qwen3.8-27b`，替换为 `deepseek-v4.1-flash-1214`（1M 上下文、工具调用、视觉）。
- 在 14 款目录模型中，Token Plan 目前支持 `kimi-k3.1-pro` 和 `deepseek-v4.1-flash-1214`，其余使用 Token API。
- 凭证验证改用 `kimi-k3.1-pro`。

## 什么是天罡智算？

天罡智算是国内领先的开放第三方 AI 产业生态市场，聚合 Kimi、DeepSeek、通义千问、GLM、MiniMax 等国内外顶级大模型，通过统一的 OpenAI 兼容协议对外提供 API 服务。

## 支持的模型

本插件仅收录权重公开可下载的模型。

### 开放权重的大语言模型（14 款）

| Model ID | 上下文 | Vision | Function Calling | Token Plan |
|---|---|---|---|---|
| kimi-k3 | 1M | ✅ | ✅ | — |
| kimi-k3.1-pro | 1M | ✅ | ✅ | ✅ |
| kimi-k2.6 | 256K | ✅ | ✅ | — |
| deepseek-v4-pro | 1M | — | ✅ | — |
| deepseek-v4-pro-0813 | 1M | — | ✅ | — |
| deepseek-v4-flash | 1M | — | ✅ | — |
| deepseek-v4-flash-0731 | 1M | — | ✅ | — |
| deepseek-v4.1-flash | 1M | ✅ | ✅ | — |
| deepseek-v4.1-flash-1017 | 1M | ✅ | ✅ | — |
| deepseek-v4.1-flash-1214 | 1M | ✅ | ✅ | ✅ |
| glm-5.3 | 1M | — | ✅ | — |
| glm-5.3-flash | 1M | ✅ | ✅ | — |
| glm-5.2 | 1M | — | ✅ | — |
| minimax-m2.5 | 1M | — | ✅ | — |

## API 端点

天罡提供两款产品，请根据您购买的产品选择对应的端点：

| 产品 | Base URL |
|---|---|
| **Token API**（按量计费） | `https://api.tiangangaitp.com/v1` |
| **Token Plan**（套餐订阅） | `https://token-plan.tiangangaitp.com/v1` |

截至 2026-12-24，Token Plan 包含 `glm-5.4`、`MiniMax-M4`、`kimi-k3.1-pro`、
`deepseek-v4.1-flash-1214`、`qwen4-max`。在本插件收录的 14 款开放权重模型中，
只有 `kimi-k3.1-pro` 和 `deepseek-v4.1-flash-1214` 支持 Token Plan；其余需用
Token API。Token Plan 中另外 3 款不在本插件开放权重目录内。

## 备用模型与重试

每个预置模型在 Dify 模型设置中都有两个可选参数：

- **备用模型（fallback_model）**：另一个天罡模型 ID。当前模型在尚未产生任何
  输出时失败，插件会改用该模型重试同一请求；备用模型与主模型使用相同的 API
  Key 和 Base URL。
- **最大重试次数（max_retries）**：0–3，默认 2。同一模型遇到 HTTP 429、500、
  502、503、504 或连接失败时，按 0.5 秒、1 秒、2 秒退避后重试；主模型重试耗尽
  后，备用模型也按相同次数重试。

切换模型前，插件会检查备用模型是否支持本次请求：有工具时支持工具调用、消息
含图片时支持视觉输入，并检查上下文长度是否足够（如果提供了 `max_tokens`，也会
计入）。未知或不兼容的备用模型会被跳过并记录警告。

HTTP 404，以及 Token Plan 返回“模型不包含在订阅内”的 401，会直接用备用模型
重试，不重试主模型。遇到 HTTP 400、401、402、403、413、422 或读取超时不会
重试。流式响应一旦已经产生任何分块，就不再重试或切换模型，避免重复输出。
这两个参数由插件处理，不会发送到天罡 API。

## 配置步骤

1. 在 Dify Marketplace 中安装本插件。
2. 进入 **设置 → 模型供应商 → 天罡智算**。
3. 点击 **添加模型**。
4. 填写 **API Key**，确认 **Base URL** 与您购买的产品一致。
5. 点击 **保存** —— 插件会自动校验凭证。
6. 预置的 14 个模型将出现在 Dify 的模型选择器中（对话、Agent、工作流等场景）。
   可在 **Model Settings** 中设置可选的备用模型与最大重试次数。

## 获取 API Key

1. 注册 [天罡智算官网](https://tiangangaitp.com)。
2. 在 **产品 → Token API**（按量计费）或 **产品 → Token Plan**（套餐订阅）处订阅。
3. 前往 **工作台 → API Keys → 创建 API Key**。
4. 复制 Key 到 Dify 中使用。

## 隐私与数据

详见 [PRIVACY.md](../PRIVACY.md)。

## 源码

本插件开源，仓库地址：
https://github.com/tiangangai/dify-provider-plugin

## 网络访问

本插件仅向以下域名发起 HTTPS 请求：

- `api.tiangangaitp.com`
- `token-plan.tiangangaitp.com`

不访问任何其他外部端点。

## 风险等级

**中等（Medium）** —— 本插件处理用户提供的内容（提示词、图片）并将其转发至天罡的 API 端点进行推理。Vision 模型接收用户上传的图片，这些图片被发送至天罡进行处理。插件本身不执行任意代码或访问本地文件系统（除运行时所需）。

## 支持的 Dify 版本

- 最低版本：**1.0.0**
- 插件运行时：Python 3.12

## 开源协议

MIT
