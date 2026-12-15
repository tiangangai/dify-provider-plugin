# 天罡智算 Dify 插件测试方案

被测对象：`tiangang-ai` v0.1.0（仓库根目录即插件包根）
测试环境：macOS / Python 3.12.15 / dify-plugin 0.10.x / Dify 1.x

## 测试分层

| 层级 | 内容 | 执行方 | 成本 |
|---|---|---|---|
| A 静态与打包 | manifest、provider、模型 yaml、包内容合规 | 我自动执行 | 0 |
| B 单元测试 | 凭证增强、凭证校验分支（Mock HTTP） | 我自动执行 | 0 |
| C 线上契约 | 天罡 `/v1/models` 与预置清单一致性 | 我自动执行 | 0（接口免 Key） |
| D 线上推理 | chat/流式/工具调用/视觉/Embedding/Rerank | 我执行，需要测试 Key | 少量积分 |
| E Dify 端到端 | 安装、配 Key、模型列表、对话、Agent、知识库 | 需你配合（见文末） | 按对话量 |

## 运行方式

```bash
cd <repo-root>

# A + B + C（无需 Key）
python3 -m unittest discover -s tests -v

# D（需要测试 Key；默认只测 1 个模型，max_tokens=8，控制成本）
TIANGANG_API_KEY=sk-xxx TIANGANG_LIVE_MODELS=qwen3.8-27b \
  python3 -m unittest discover -s tests -p "test_live_api.py" -v

# D 全量模型冒烟（20 个模型各 1 次，max_tokens=8）
TIANGANG_API_KEY=sk-xxx TIANGANG_LIVE_MODELS=all \
  python3 -m unittest discover -s tests -p "test_live_api.py" -v
```

可选环境变量：
- `TIANGANG_BASE_URL`：默认 `https://api.tiangangaitp.com/v1`
- `TIANGANG_TOKEN_PLAN_KEY`：提供后追加 Token Plan 端点测试
- `TIANGANG_VISION_TEST=1`：启用视觉测试（会发送一张极小 PNG）
- `TIANGANG_SKIP_NETWORK=1`：只跑 A/B

## 用例清单

### A. 静态与打包（自动）

| ID | 用例 | 预期 |
|---|---|---|
| ST-01 | manifest 必填字段 | `name/version/author/type/runner/plugins` 齐全，`author != langgenius` |
| ST-02 | runner 配置 | `language=python`、`version=3.12`、`entrypoint=main` |
| ST-03 | `plugins.models` 指向的 provider yaml 存在 | 文件存在且可解析 |
| ST-04 | provider yaml 关键字段 | `supported_model_types` = llm/text-embedding/rerank；含 predefined 与 customizable |
| ST-05 | 预置模型 glob 可命中 | llm=20、embedding=1、rerank=1 |
| ST-06 | 模型声明可被 SDK 解析 | 22 个 yaml 全部通过 `AIModelEntity` 校验 |
| ST-07 | model id 与文件名一致、全局唯一 | 无重复、无错配 |
| ST-08 | `_position.yaml` 与模型集合一致 | 双向无缺漏、无重复 |
| ST-09 | 能力标注与能力矩阵一致 | 20 个 LLM 的 `tool-call`/`vision` 与既定矩阵完全一致 |
| ST-10 | `features` 仅含合法枚举 | 只允许 `tool-call`、`vision` |
| ST-11 | 包内容合规 | 不含 `__pycache__/`、`*.pyc`、`.DS_Store`、`.env`、`.git/` |
| ST-12 | 包内容完整且与源码同步 | 含 manifest/README/PRIVACY/模型 yaml；`main.py`、`llm.py` 与磁盘一致（防止装到旧包） |

### B. 单元测试（自动，Mock HTTP）

| ID | 用例 | 预期 |
|---|---|---|
| UT-01 | 20 个预置 LLM 凭证注入 | `mode=chat`、`context_size` 正确，原凭证不丢 |
| UT-02 | 自定义模型凭证不被改写 | 原样透传 |
| UT-03 | 未知模型兜底 | 不抛异常，原样返回 |
| UT-04 | 凭证校验：缺 api_key | `CredentialsValidateFailedError`，提示 API Key |
| UT-05 | 凭证校验：缺 endpoint | 提示 Base URL |
| UT-06 | 凭证校验：HTTP 200 | 通过 |
| UT-07 | 凭证校验：401 | 提示 401 / Key 无效 |
| UT-08 | 凭证校验：404 | 提示 404 / 端点错误 |
| UT-09 | 凭证校验：400 且提到 model | 自动 fallback 到 `minimax-m2.5` |
| UT-10 | 凭证校验：400 其他原因 | 直接报错，不 fallback |
| UT-11 | 凭证校验：网络异常 | 友好报错，不抛原始栈 |
| UT-12 | Base URL 归一化 | 无 `/v1` 自动补；尾部斜杠不重复 |

### C. 线上契约（自动，免 Key）

| ID | 用例 | 预期 |
|---|---|---|
| API-01 | 两端点 `/v1/models` 可访问 | HTTP 200，JSON 含 `data[]` |
| API-02 | 20 个预置 LLM 在 Token API 存在 | 全部命中 |
| API-03 | 预置 Embedding 在 Token API 存在 | 命中（**当前失败**：线上为 `qwen3.7-text-embedding`） |
| API-04 | 预置 Rerank 在线上存在 | 命中（**当前失败**：线上为 `qwen3-rerank`） |
| API-05 | 预置 LLM 在 Token Plan 存在 | 全部命中 |
| API-06 | 新模型漂移报告 | 输出线上新增、插件未覆盖的 LLM |

### D. 线上推理（需要 Key，默认最小成本）

| ID | 用例 | 预期 |
|---|---|---|
| LV-01 | 单模型 chat（非流式） | 200，`choices[0].message.content` 非空 |
| LV-02 | 流式输出 | SSE 分块，以 `[DONE]` 结束 |
| LV-03 | 工具调用 | 返回 `tool_calls` |
| LV-04 | 视觉输入（可选） | 能描述测试图片 |
| LV-05 | 参数透传 | `max_tokens` 生效，`stop` 生效 |
| LV-06 | 非法模型 | 4xx，错误信息可读 |
| LV-07 | 错误 Key | 401 |
| LV-08 | Token Plan 端点 chat | 200 |
| LV-09 | Embedding | 200，向量维度 > 0 |
| LV-10 | Rerank | 200，返回排序（未上线则标记 xfail） |
| LV-11 | 20 模型全量冒烟 | 每个模型 1 次、`max_tokens=8`，全部 200 |

### E. Dify 端到端（需你配合）

| ID | 用例 | 预期 |
|---|---|---|
| E2E-01 | 安装 .difypkg | 安装成功，无签名报错 |
| E2E-02 | 配置 Token API 凭证 | 校验通过 |
| E2E-03 | 配置 Token Plan 凭证 | 校验通过 |
| E2E-04 | 模型列表 | 22 个预置模型出现 |
| E2E-05 | 聊天助手对话（非流式/流式） | 正常回复 |
| E2E-06 | Agent 节点 + 工具 | 工具被调用并返回 |
| E2E-07 | 图片输入 | 视觉模型可识别 |
| E2E-08 | 知识库 Embedding | 索引成功、可检索 |
| E2E-09 | 知识库 Rerank | 检索设置可选、生效 |
| E2E-10 | 自定义模型 | 添加线上新模型 ID 后可用 |
| E2E-11 | 错误 Key | 前端提示可读，不出现 Python 栈 |
| E2E-12 | 卸载重装/升级 | 凭证与模型列表恢复 |

## E2E 手工步骤（你执行）

1. 插件页 → 卸载旧版 → 通过本地文件安装 `dist/tiangang-ai-0.1.0.difypkg`
2. 设置 → 模型供应商 → 天罡智算 → 添加 API Key（Token API，Base URL 用默认）
3. 依次验证 E2E-04 ~ E2E-10
4. 任一失败，截图错误弹窗（含 `req_id`）发我

### E2E 执行结果（2026-12-10，浏览器自动化）

| 用例 | 结果 | 证据 |
|---|---|---|
| E2E-01 安装 | ✅ | 通过"集成 → 安装 → 本地集成包"上传新包，提示"安装成功" |
| E2E-02 Token API 凭证 | ✅ | 供应商卡片显示 `API KEY 1`；错误 Key 测试后凭证仍可用 |
| E2E-04 模型列表 | ✅ | 卡片显示 **22 个模型**；20 个 LLM + `qwen3-rerank`（30K）+ `qwen3.7-text-embedding`（131K）；`kimi-k2.7-code` 已移除 |
| E2E-05 对话 | ✅ | 现有 Chatflow（LLM 节点 `DeepSeek V4.1 Flash`）运行成功，返回"天罡插件测试成功。" |
| E2E-06 Agent + 工具 | ⚠️ 发现问题 | 现有 Agent 使用 `DeepSeek V4.1 Flash`，模型把工具调用输出为 DSML 文本（`shell_run`），Dify 未解析为 `tool_calls`，工具未执行；同一模型直连 API 的 `tool_calls` 正常 |
| E2E-07 视觉 | ⚠️ 部分 | API 层已实测 9 个视觉模型可用；Dify UI 图片上传未执行 |
| E2E-08 Embedding | ✅ | 新建知识库，文档显示"嵌入已完成"，Embedding 模型为"通义千问3.7 文本向量" |
| E2E-09 Rerank | ✅ | 召回测试查询"紫电猞猁"，Top1 命中关键词，Score 1.00；设置页确认 Rerank 模型为"通义千问 Rerank" |
| E2E-10 自定义模型 | ⚠️ 部分 | "添加模型"表单 8 个字段正确渲染；未保存（缺少可输入的测试 Key） |
| E2E-11 错误 Key | ✅ | 添加无效 Key 后提示 `Invalid API Key (401 Unauthorized)...`，无 Python 栈；随后取消，未污染现有凭证 |
| E2E-12 升级安装 | ✅ | 0.1.0 覆盖安装成功，原有凭证保留 |
| E2E-03 Token Plan | ⏭ 未执行 | 无 `sk-tp` Key |

> Agent 问题建议：Dify 标记为"推荐用于 Agent 任务"的模型为 DeepSeek V4 Flash / V4 Pro / Kimi K2.6 / 通义千问3.7 Max，`DeepSeek V4.1 Flash` 不在其中，Agent 场景建议优先使用推荐模型。



## 执行记录（2026-12-10 最终）

命令：`TIANGANG_LIVE_MODELS=all TIANGANG_VISION_TEST=1 python3 -m unittest discover -s tests -v`

结果：49 项 / 48 通过 / 1 跳过（未提供 Token Plan `sk-tp` Key）

| 结论 | 内容 |
|---|---|
| ✅ 通过 | 安装包结构、22 个模型声明、凭证注入（20 个）、凭证校验全分支、20 模型可达性、流式、工具调用、视觉、Embedding、Rerank、非法 Key/模型错误处理 |
| ✅ 已修复 | Embedding 改为 `qwen3.7-text-embedding`（128K），Rerank 改为 `qwen3-rerank`（30K） |
| ✅ 已修复 | 新增 5 个 LLM：`kimi-k3.1-pro`、`kimi-k3.1-pro-highspeed`、`glm-5.4`、`qwen4-max`、`deepseek-v4.1-flash-1017` |
| ✅ 已修复 | 移除 `kimi-k2.7-code`（线上调用稳定 404） |
| ✅ 已修复 | 打包产物曾包含 `__pycache__`、`.pyc`、`.DS_Store`；已新增 `.difyignore` 并重新打包 |
| ℹ️ 说明 | `MiniMax-H3` 是视频生成模型，不属于 LLM/Embedding/Rerank，未收录 |
| ℹ️ 说明 | `glm-5.4`、`kimi-k3.1-pro-highspeed`、`qwen4-max` 仅 Token API 提供，Token Plan 暂不支持 |
| ⚠️ 观察 | `max_tokens` 只约束可见内容，`usage.completion_tokens` 含推理 token，可能大于 `max_tokens` |
| ⏭ 未测 | Token Plan 端点（需要 `sk-tp` Key）|

### 能力实测（新模型）

| 模型 | 上下文（厂商文档） | Function Calling | Vision |
|---|---|---|---|
| kimi-k3.1-pro | 1M | ✅ | ✅ |
| kimi-k3.1-pro-highspeed | 1M | ✅ | ✅ |
| glm-5.4 | 1M | ✅ | ✅ |
| qwen4-max | 1M | ✅ | ✅（图片需 ≥ 一定尺寸）|
| deepseek-v4.1-flash-1017 | 1M | ✅ | ✅ |

## 回归记录（2026-12-13）

新增 `model-catalog` 后补充了 5 项一致性测试（目录结构、模型集合、元数据、ignored 冲突、端点 URL）。

```bash
python3 scripts/validate_model_catalog.py     # Catalog OK: 22 models, 6 ignored entries
python3 scripts/check_model_drift.py          # No drift detected
TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests -v
# Ran 54 tests — OK (skipped=17，网络/实时用例按开关跳过)
```


