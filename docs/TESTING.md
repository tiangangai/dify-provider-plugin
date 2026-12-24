# 天罡智算 Dify 插件测试方案

被测对象：`tiangang-ai` v0.1.1（仓库根目录即插件包根）

当前模型目录：**14 个开放权重 LLM**；v0.1.1 不提供 Embedding / Rerank 模型，也不包含闭源模型。

测试环境：macOS / Python 3.12 / dify-plugin 0.10.x / Dify 1.x

> 2026-12-10 与 2026-12-13 的历史测试记录对应当时的 22 模型版本（含 Embedding / Rerank），已被当前 14 模型版本取代。当前版本的实测结果见文末。

## 测试分层

| 层级 | 内容 | 执行方 | 成本 |
|---|---|---|---|
| A 静态与打包 | manifest、provider、模型 yaml、包内容合规 | 自动执行 | 0 |
| B 单元测试 | 凭证增强、凭证校验分支（Mock HTTP） | 自动执行 | 0 |
| C 线上契约 | 天罡 `/v1/models` 与预置清单一致性 | 自动执行（需要两个 API Key） | 0 |
| D 线上推理 | chat/流式/工具调用/视觉/14 模型冒烟 | 需要测试 Key | 少量积分 |
| E Dify 端到端 | 安装、配 Key、模型列表、对话、Agent、视觉 | 需人工配合 | 按对话量 |

## 运行方式

```bash
cd <repo-root>

# A + B（无需 Key；跳过网络用例）
TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests -v

# D（需要测试 Key；默认只测 1 个模型，max_tokens=8，控制成本）
TIANGANG_API_KEY=sk-xxx TIANGANG_LIVE_MODELS=deepseek-v4-flash \
  python3 -m unittest discover -s tests -p "test_live_api.py" -v

# D 全量模型冒烟（14 个模型各 1 次，max_tokens=8）
TIANGANG_API_KEY=sk-xxx TIANGANG_LIVE_MODELS=all \
  python3 -m unittest discover -s tests -p "test_live_api.py" -v
```

可选环境变量：

- `TIANGANG_BASE_URL`：默认 `https://api.tiangangaitp.com/v1`
- `TIANGANG_API_KEY`：Token API 推理与 Token API `/v1/models` 契约测试所需
- `TIANGANG_TOKEN_PLAN_KEY`：Token Plan `/v1/models` 契约测试与 Token Plan 推理测试所需
- `TIANGANG_VISION_TEST=1`：启用视觉测试（会发送一张极小 PNG）
- `TIANGANG_SKIP_NETWORK=1`：跳过所有网络用例，只跑 A/B 与本地打包检查

## 用例清单

### A. 静态与打包（自动）

| ID | 用例 | 预期 |
|---|---|---|
| ST-01 | manifest 必填字段 | `name/version/author/type/runner/plugins` 齐全，`author != langgenius` |
| ST-02 | runner 配置 | `language=python`、`version=3.12`、`entrypoint=main` |
| ST-03 | `plugins.models` 指向的 provider yaml 存在 | 文件存在且可解析 |
| ST-04 | 模型权限 | 仅开启 `llm`，未开启 `text_embedding` / `rerank` |
| ST-05 | provider 模型类型 | `supported_model_types = [llm]`；支持 predefined 与 customizable |
| ST-06 | 预置模型 glob 可命中 | `models/llm/*.yaml` 命中 14 个模型 |
| ST-07 | provider 凭证字段 | `api_key`、`endpoint_url` 存在，`endpoint_url` 变量名不可改 |
| ST-08 | model_sources | 仅 `models/llm/llm.py` 且文件存在 |
| ST-09 | model id 与文件名一致、全局唯一 | 无重复、无错配 |
| ST-10 | 能力标注与能力矩阵一致 | 14 个 LLM 的 `tool-call` / `vision` 与预期矩阵一致 |
| ST-11 | `features` 仅含合法枚举 | 只允许 `tool-call`、`vision` |
| ST-12 | 不包含 Embedding / Rerank | `models/text_embedding/`、`models/rerank/` 不存在 |
| ST-13 | `_position.yaml` 与模型集合一致 | 14 个 ID 双向无缺漏、无重复，首项为 `kimi-k3` |
| ST-14 | 模型声明可被 SDK 解析 | 14 个 yaml 全部通过 `AIModelEntity` 校验 |
| ST-15 | 包内容合规 | 不含 `__pycache__/`、`*.pyc`、`.DS_Store`、`.env`、`.git/` |
| ST-16 | 包内容完整 | 必需文件齐全；包内 `models/llm/*.yaml` 为 14 + `_position.yaml` |
| ST-17 | 包与源码同步 | `manifest.yaml`、`main.py`、`llm.py`、`provider/tiangang.py` 与磁盘一致 |
| ST-18 | 包体大小 | 小于 50 MB |
| ST-19 | fallback / retry 参数声明 | 14 个模型都有 `fallback_model`（string，可选）与 `max_retries`（int，0–3，默认 2） |

### B. 单元测试（自动，Mock HTTP）

| ID | 用例 | 预期 |
|---|---|---|
| UT-01 | 14 个预置 LLM 凭证注入 | `mode=chat`、`context_size`、`function_calling_type`、`vision_support` 正确，原凭证不丢 |
| UT-02 | 凭证注入不改写入参 | 原凭证字典不变 |
| UT-03 | 自定义模型凭证不被改写 | 原样透传 |
| UT-04 | 未知模型兜底 | 不抛异常，原样返回 |
| UT-05 | 凭证校验：缺 api_key | `CredentialsValidateFailedError`，提示 API Key |
| UT-06 | 凭证校验：缺 endpoint | 提示 Base URL |
| UT-07 | 凭证校验：HTTP 200 | 通过 |
| UT-08 | 凭证校验：401 | 提示 401 / Key 无效 |
| UT-09 | 凭证校验：404 | 提示 404 / 端点错误 |
| UT-10 | 凭证校验：400 且提到 model | 自动 fallback 到 `minimax-m2.5` |
| UT-11 | 凭证校验：400 其他原因 | 直接报错，不 fallback |
| UT-12 | 凭证校验：网络异常 | 友好报错，不抛原始栈 |
| UT-13 | Base URL 归一化 | 无 `/v1` 自动补；尾部斜杠不重复 |
| UT-14 | 凭证校验请求成本 | 使用轻量模型、`max_tokens=1` |
| UT-15 | fallback / retry 参数与错误分类 | 插件参数不发送上游；429/5xx/连接失败重试，404 与 Token Plan 401 走 fallback，400/401/413/422/读超时不重试 |
| UT-16 | fallback / retry 行为（`test_recovery.py`，13 项） | 重试成功、重试耗尽后 fallback、流式已输出不回退、工具/视觉/上下文不兼容时跳过、fallback 参数与凭证正确 |
| UT-17 | model-drift 鉴权（`test_drift.py`，2 项） | `fetch_models` 带 Bearer；缺 Key 时写出失败报告且不发请求 |

### C. 线上契约（自动，需要两个产品 API Key）

| ID | 用例 | 预期 |
|---|---|---|
| API-01 | 两端点 `/v1/models` 可访问 | HTTP 200，JSON 含 `data[]` |
| API-02 | 14 个预置 LLM 在 Token API 存在 | 全部命中 |
| API-03 | Token Plan 当前支持的目录模型在 Token Plan 存在 | 全部命中（kimi-k3.1-pro、deepseek-v4.1-flash-1214；2026-12-24 实测） |
| API-04 | 新模型漂移报告 | 输出线上新增且不在目录 / ignored 列表中的模型 |

### D. 线上推理（需要 Key，默认最小成本）

| ID | 用例 | 预期 |
|---|---|---|
| LV-01 | 单模型 chat（非流式） | 200，`choices[0].message.content` 非空 |
| LV-02 | 流式输出 | SSE 分块，以 `[DONE]` 结束 |
| LV-03 | 工具调用 | 返回 `tool_calls` |
| LV-04 | 参数透传 | `max_tokens` 生效 |
| LV-05 | 非法模型 | 4xx，错误信息可读 |
| LV-06 | 错误 Key | 401 |
| LV-07 | Token Plan 端点 chat | 200 |
| LV-08 | 视觉输入（可选） | 能描述测试图片 |
| LV-09 | 14 模型全量冒烟 | 每个模型 1 次、`max_tokens=8`，全部 200 |
| LV-10 | Token Plan 401 fallback | `kimi-k3` + `fallback_model=kimi-k3.1-pro`，非流式与流式均成功（返回结果 model 为 fallback） |

### E. Dify 端到端（需人工配合）

| ID | 用例 | 预期 |
|---|---|---|
| E2E-01 | 安装 .difypkg | 安装成功，无签名报错 |
| E2E-02 | 配置 Token API 凭证 | 校验通过 |
| E2E-03 | 配置 Token Plan 凭证 | 校验通过 |
| E2E-04 | 模型列表 | **14 个预置 LLM** 出现，无 Embedding / Rerank 卡片 |
| E2E-05 | 聊天助手对话（非流式/流式） | 正常回复 |
| E2E-06 | Agent 节点 + 工具 | 工具被调用并返回 |
| E2E-07 | 图片输入 | 视觉模型可识别 |
| E2E-08 | 自定义模型 | 添加模型 ID 后可用 |
| E2E-09 | 错误 Key | 前端提示可读，不出现 Python 栈 |
| E2E-10 | 卸载重装/升级 | 凭证与模型列表恢复 |
| E2E-11 | fallback 参数 | Model Settings 显示 Fallback model / Max retries；Token Plan 下 Kimi K3 使用 `fallback_model=kimi-k3.1-pro` 可正常回答 |

## 0.1.1 回归结果（2026-12-24）

```bash
python3 scripts/validate_model_catalog.py
# Catalog OK: 14 models (14 llm), 15 ignored entries

TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests
# Ran 68 tests — OK (skipped=14，网络/实时/预构建包相关用例按环境跳过)

python3 ../toolkit/validator/validate-difypkg.py \
  dist/tiangang-ai-0.1.1.difypkg --toolkit-dir ../toolkit \
  --output-dir ./validation-report \
  --pr-body-file .github/marketplace/pr-body-0.1.1.md
# Blocking failures: 0
```

打包产物（`dist/tiangang-ai-0.1.1.difypkg`）：29 个文件，40,443 bytes，含 14 个模型 yaml + `_position.yaml` + `models/llm/recovery.py`，不含 Embedding / Rerank，也不含缓存、虚拟环境或密钥。

### 上游 live API 回归（2026-12-24）

```bash
TIANGANG_API_KEY=<Token API key> TIANGANG_TOKEN_PLAN_KEY=<Token Plan key> \
TIANGANG_LIVE_MODELS=all TIANGANG_VISION_TEST=1 \
  python -m unittest discover -s tests -p "test_live_api.py" -v
# Ran 14 tests — OK
```

结果：Token API / Token Plan 契约、14 个模型可达性、非流式与流式 chat、工具调用、参数透传、非法 Key/模型、视觉输入均通过；Token Plan 目录模型 `kimi-k3.1-pro`、`deepseek-v4.1-flash-1214` 通过 chat 契约测试；LV-10 通过真实 Token Plan 401 触发 fallback，并在流式与非流式下成功返回 `kimi-k3.1-pro` 的结果。

### Dify Community 1.20.0 端到端实测（0.1.0，2026-12-15；0.1.1 未在 Dify 中重跑）

在自建 Dify Community 1.20.0 测试工作区完成：

- 本地安装 `dist/tiangang-ai-0.1.0.difypkg`：成功，供应商卡片显示 Tiangang AI 0.1.0，类型仅 LLM；
- 配置 Token API 凭证：保存成功，provider 返回 `{"result":"success"}`；
- 模型目录：Dify 返回 14 条预定义 LLM（全部 `status=active`），无 Embedding / Rerank；
- 聊天：Chatbot Web App 使用 `deepseek-v4.1-flash` 与 `kimi-k3` 均能正常回答；
- 视觉：`kimi-k3` 上传红色圆形测试图后回答 `Red`；
- Agent 工具调用：`kimi-k3.1-pro` + 内置 `Current Time` 工具，成功调用并返回当前时间；
- 问题与修复：首次 Dify Agent 测试中预定义模型没有把 `function_calling_type` 标记传给 OAICompat 基类，导致不发送 `tools`；已在 `models/llm/llm.py` 从模型 `features` 自动补齐 `function_calling_type` / `vision_support`，并增加单元测试，重新打包后在 Dify 1.20.0 回归通过。
- Token Plan：另外配置了一个 Token Plan 凭证（Base URL 为 `https://token-plan.tiangangaitp.com/v1`）并设为默认；`glm-5.3`、`minimax-m2.5`、`kimi-k3.1-pro`、`deepseek-v4.1-flash-1017`、`qwen3.8-27b` 五个模型在 Chatbot Web App 中均正常回答。Token Plan API 对另外 9 个模型返回 401 `not included in your Token Plan subscription`；测试后已将默认凭证恢复为 Token API。
- Fallback（2026-12-17 补充）：默认凭证设为 Token Plan，把测试 Chatbot 的模型改为 `kimi-k3`（Token Plan 不包含），在模型设置中保存 `fallback_model=kimi-k3.1-pro`、`max_retries=0`；Debug & Preview 成功返回 `ok`。Model Settings 中可见 Fallback model 与 Max retries 两个参数。测试后已恢复默认凭证为 Token API，并把 app 模型恢复为 DeepSeek V4.1 Flash 1017。

Dify Cloud 未测试；自定义模型路径未做端到端测试。

### 已知限制

- Dify Cloud 未测试；2026-12-10 的 Dify 1.17.1 记录对应旧的 22 模型版本，已被本次 14 模型版本的 Dify 1.20.0 结果取代。
- Token Plan 的可用模型在 2026-12-24 已变化；在本插件 14 款开放权重模型中，目前 `kimi-k3.1-pro` 和 `deepseek-v4.1-flash-1214` 属于 Token Plan，其余使用 Token API。模型目录的 `endpoints` 已按此标注。新的 Token Plan 还列有本插件目录之外的模型。
- Dify 中的自定义模型路径尚未做端到端验证。
- Fallback / retry 参数仅对 14 个预定义模型提供；自定义模型路径没有这两个参数。重试使用固定 0.5/1/2 秒退避，不读取服务器的 `Retry-After`；流式已输出后不重试、不回退。
