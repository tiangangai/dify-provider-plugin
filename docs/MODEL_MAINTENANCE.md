# 模型维护指南

天罡线上模型会持续更新。本指南描述新增、下线或调整模型时的标准流程。

## 1. 获取线上模型清单

两个端点都无需 Key：

```bash
curl -s https://api.tiangangaitp.com/v1/models | python3 -m json.tool
curl -s https://token-plan.tiangangaitp.com/v1/models | python3 -m json.tool
```

注意：

- Token Plan 是 Token API 的子集，部分模型只在 Token API 提供（例如当前
  `glm-5.4`、`kimi-k3.1-pro-highspeed`、`qwen4-max`）。
- 视频、图片、语音模型（Seedance、Seedream、WAN、TTS 等）不属于本插件支持的
  LLM / Embedding / Rerank 类型，不要收录。
- `kimi-k2.7-code` 曾出现在 `/v1/models` 但调用稳定返回 404，已下线；遇到同类
  “列表有、调用 404”的模型，先确认上游可用性再决定是否收录。

## 2. 验证能力，不要猜测

对每个新 LLM 至少验证：

1. **基础对话**：`POST /v1/chat/completions`，`max_tokens` 设为 16，确认 200。
2. **Function Calling**：传入一个简单的 tool 定义，确认返回
   `choices[0].message.tool_calls`（而不是把 tool 调用写成纯文本）。
3. **Vision**：传一张至少 256×256 的 PNG，确认 200。部分模型（如
   `qwen4-max`）会拒绝过小的图片。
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
| `dist/` | 重新打包（不入库） |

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
```

Embedding / Rerank 使用 `model_type: text-embedding` / `rerank`，不需要
`mode` 和 `features`。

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
