# 天罡智算 — Dify 模型供应商插件

让天罡智算的前沿模型阵容直接出现在您的 Dify 工作区里——无需手动配置通用 OpenAI 端点。

## 什么是天罡智算？

天罡智算是国内领先的开放第三方 AI 产业生态市场，聚合 Kimi、DeepSeek、通义千问、GLM、MiniMax 等国内外顶级大模型，通过统一的 OpenAI 兼容协议对外提供 API 服务。

## 支持的模型

### 大语言模型（20 款）

| Model ID | 上下文 | Vision | Function Calling |
|---|---|---|---|
| kimi-k3 | 1M | ✅ | ✅ |
| kimi-k3.1-pro | 1M | ✅ | ✅ |
| kimi-k3.1-pro-highspeed | 1M | ✅ | ✅ |
| kimi-k2.6 | 256K | ✅ | ✅ |
| deepseek-v4-pro | 1M | — | ✅ |
| deepseek-v4-pro-0813 | 1M | — | ✅ |
| deepseek-v4-flash | 1M | — | ✅ |
| deepseek-v4-flash-0731 | 1M | — | ✅ |
| deepseek-v4.1-flash | 1M | ✅ | ✅ |
| deepseek-v4.1-flash-1017 | 1M | ✅ | ✅ |
| qwen4-max | 1M | ✅ | ✅ |
| qwen3.8-max | 1M | ✅ | ✅ |
| qwen3.8-27b | 1M | ✅ | ✅ |
| qwen3.7-max | 1M | ✅ | ✅ |
| qwen3.7-plus | 1M | ✅ | ✅ |
| glm-5.4 | 1M | ✅ | ✅ |
| glm-5.3 | 1M | — | ✅ |
| glm-5.3-flash | 1M | ✅ | ✅ |
| glm-5.2 | 1M | — | ✅ |
| minimax-m2.5 | 1M | — | ✅ |

### 向量模型（Embedding）

| Model ID | 上下文 |
|---|---|
| qwen3.7-text-embedding | 128K |

### 重排序模型（Rerank）

| Model ID | 上下文 |
|---|---|
| qwen3-rerank | 30K |

## API 端点

天罡提供两款产品，请根据您购买的产品选择对应的端点：

| 产品 | Base URL |
|---|---|
| **Token API**（按量计费） | `https://api.tiangangaitp.com/v1` |
| **Token Plan**（套餐订阅） | `https://token-plan.tiangangaitp.com/v1` |

## 配置步骤

1. 在 Dify Marketplace 中安装本插件。
2. 进入 **设置 → 模型供应商 → 天罡智算**。
3. 点击 **添加模型**。
4. 填写 **API Key**，确认 **Base URL** 与您购买的产品一致。
5. 点击 **保存** —— 插件会自动校验凭证。
6. 预置的 22 个模型将出现在 Dify 的模型选择器中（对话、Agent、知识库等场景）。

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

**中等（Medium）** —— 本插件处理用户提供的内容（提示词、图片、文档）并将其转发至天罡的 API 端点进行推理。Vision 模型接收用户上传的图片，这些图片被发送至天罡进行处理。插件本身不执行任意代码或访问本地文件系统（除运行时所需）。

## 支持的 Dify 版本

- 最低版本：**1.0.0**
- 插件运行时：Python 3.12

## 开源协议

MIT
