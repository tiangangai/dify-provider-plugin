# 发布流程

## 1. 确定版本号

同时修改：

- `manifest.yaml` 的 `version`
- `manifest.yaml` 的 `meta.version`
- `CHANGELOG.md`

版本号遵循 `主版本.次版本.补丁版本`，且必须在 Dify Marketplace 中唯一。

## 2. 更新文档

- `README.md`（英文，Marketplace 硬性要求）
- `readme/README_zh_Hans.md`（中文）
- 模型表、能力标注、最低 Dify 版本

## 3. 跑测试

```bash
TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests -v
```

有测试 Key 时再跑线上用例（会产生少量费用）：

```bash
TIANGANG_API_KEY=sk-xxx TIANGANG_LIVE_MODELS=all \
  python3 -m unittest discover -s tests -p "test_live_api.py" -v
```

## 4. 打包

```bash
./scripts/package.sh
```

产物：`dist/tiangang-ai-<version>.difypkg`

打包后抽查：

```bash
unzip -l dist/tiangang-ai-0.1.1.difypkg | \
  grep -E "__pycache__|\.pyc|\.DS_Store|\.env|\.git/"
```

应当没有任何输出。

## 5. 提交 Marketplace PR

1. Fork `langgenius/dify-plugins`。
2. 新建目录 `<author>/<plugin-name>/`，只提交一个文件：
   `<author>/<plugin-name>/<plugin-name>-<version>.difypkg`
   本插件为 `tiangangai/tiangang-ai/tiangang-ai-0.1.1.difypkg`。
3. PR 描述必须包含：
   - 插件用途与能力范围
   - 风险等级与理由（本插件为 Medium）
   - 网络访问域名：`api.tiangangaitp.com`、`token-plan.tiangangaitp.com`
   - 源码仓库：https://github.com/tiangangai/dify-provider-plugin
4. 记录 PR 链接与提交时间。
5. 14 天内处理完评审意见；30 天未处理会被关闭且不可重开。

## 6. 发布后

- 在 GitHub Releases 附上 `.difypkg`（可选）。
- 更新 CHANGELOG。
- 若模型列表有变更，同步检查 `docs/MODEL_MAINTENANCE.md` 中的说明是否仍准确。
