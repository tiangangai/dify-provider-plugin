# 模型维护指南

天罡线上模型会持续更新。本指南描述新增、下线或调整模型时的标准流程。

## 1. 获取线上模型清单

两个端点都需要对应产品的 API Key：

```bash
curl -s -H "Authorization: Bearer $TIANGANG_API_KEY" \
  https://api.tiangangaitp.com/v1/models | python3 -m json.tool
curl -s -H "Authorization: Bearer $TIANGANG_TOKEN_PLAN_KEY" \
  https://token-plan.tiangangaitp.com/v1/models | python3 -m json.tool
```

注意：

- Token Plan 是 Token API 的子集，部分模型可能只在 Token API 提供；以模型目录的
  `endpoints` 字段为准。Token Plan 的 `/v1/models` 需要 Token Plan Key，且
  返回的列表按订阅范围返回（2026-12-24 核实）。当前在本插件的 14 款开放权重
  模型中，`kimi-k3.1-pro` 和 `deepseek-v4.1-flash-1214` 属于该订阅；订阅列表
  里还有本插件目录之外的模型。
- v0.1.0 只上架 LLM 模型，且只收录产品负责人确认**开放权重**的模型。闭源模型、
  未确认权重的模型不要收录。
- 视频、图片、语音模型（Seedance、Seedream、WAN、TTS 等）不属于本插件支持的
  LLM 类型，不要收录。
- `kimi-k2.7-code` 曾出现在 `/v1/models` 但调用稳定返回 404，已下线；遇到同类
  “列表有、调用 404”的模型，先确认上游可用性再决定是否收录。

## 2. 验证能力，不要猜测

对每个新 LLM 至少验证：

1. **基础对话**：`POST /v1/chat/completions`，`max_tokens` 设为 16，确认 200。
2. **Function Calling**：传入一个简单的 tool 定义，确认返回
   `choices[0].message.tool_calls`（而不是把 tool 调用写成纯文本）。
3. **Vision**：传一张至少 256×256 的 PNG，确认 200。部分视觉模型会拒绝过小的图片。
4. **上下文长度**：以厂商官方文档为准；文档缺失时向产品负责人确认，禁止猜测。

参考命令：

```bash
export TIANGANG_API_KEY=sk-xxx
export TIANGANG_BASE_URL=https://api.tiangangaitp.com/v1
python3 -m unittest discover -s tests -p "test_live_api.py" -v
```

## 3. 修改文件清单

新增 LLM 时，以下文件必须一起改：

| 文件 | 改动 |
|---|---|
| `models/llm/<model>.yaml` | 新建模型声明 |
| `models/llm/_position.yaml` | 加入模型 ID，按展示顺序 |
| `README.md` | 更新模型表、数量 |
| `readme/README_zh_Hans.md` | 同步中文模型表 |
| `tests/helpers.py` | 更新 `EXPECTED_LLM`、`EXPECTED_VISION` |
| `docs/MODEL_LICENSES.md` | 更新模型清单与许可证说明 |
| `CHANGELOG.md` | 记录新增模型 |
| `dist/` | 重新打包（不入库） |

每个模型 YAML 必须包含 `fallback_model` 与 `max_retries` 两个可选参数规则；
`tests/test_static.py` 的 ST-19 会检查它们。新增模型时直接复用以下模板。

模型 YAML 模板：

```yaml
model: <model-id>
model_type: llm
model_properties:
  mode: chat
  context_size: <官方上下文长度>
  max_chunks: 1
features:
  - tool-call
  - vision        # 仅当实测支持图片输入时添加
label:
  en_US: <English label>
  zh_Hans: <中文名称>
parameter_rules:
  - name: fallback_model
    label: {en_US: Fallback model, zh_Hans: 备用模型}
    type: string
    required: false
  - name: max_retries
    label: {en_US: Max retries, zh_Hans: 最大重试次数}
    type: int
    default: 2
    min: 0
    max: 3
    required: false
```

本插件只支持 LLM 类型；不要添加 Embedding 或 Rerank 模型。

## 4. 下线模型

1. 删除对应 YAML。
2. 从 `_position.yaml` 移除。
3. 从两份 README 和 `tests/helpers.py` 移除。
4. 在 `CHANGELOG.md` 记录移除原因和版本号。
5. 重新打包、跑测试。

## 5. 验证与发版

```bash
TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests -v
python3 -m unittest discover -s tests -v
./scripts/package.sh
```

发版流程见 [RELEASE.md](./RELEASE.md)。
