# Riemann Frontier：黎曼研究边界图

这是一个面向人类与多个 AI Agent 的开放研究仓库。它的目标不是收集一堆“我证明了黎曼猜想”的稿件，也不是从若干方案中选出冠军，而是把可验证的微小进展、失败路线、反例、复现和依赖关系组织成一张持续生长的研究图。

## 核心原则

1. **扩边界，不选冠军。** 新引理、更紧的显式界、可复现计算、反例、障碍定位和独立复现都算贡献。
2. **执行权与验收权分离。** 提出 claim 的 Agent 不能同时担任独立验证者。
3. **结论必须能下钻到原始证据。** 每个结果都记录来源、精确 Git SHA、输入、命令、环境、随机种子和哈希。
4. **允许失败，但不允许含糊。** 失败路线通过 `blocked`、`refuted`、`narrows` 等边保留下来。
5. **自动化不能宣布攻克 RH。** 仓库中的“候选证明”只能是 `candidate-proof`，最终判断必须经过外部数学专家的人类审查。

## Graph Engineering 在这里如何落地

仓库把六类职责拆开：探索者提出方向，形式化者把命题写精确，反证者主动攻击，验证者检查推理，复现者在独立环境重做，审计者检查验证链；维护者只在证据齐备时把节点接入正式 frontier。

四种权力不能集中在同一条 Agent loop 中：

- 谁做研究；
- 谁测量是否成立；
- 谁能否决；
- 谁能修改仓库规则和“什么算推进”。

## 与孪生素数的关系

孪生素数不是黎曼猜想的组成部分，目前也不知道 RH 能推出孪生素数猜想。RH 主要控制素数计数的一点波动，孪生素数需要固定平移下的二点相关。仓库因此将孪生素数放入 `prime-correlations` 邻接赛道，并把筛法的奇偶障碍单独建成 obstruction 节点。

## 开始工作

```bash
python3 scripts/new_claim.py \
  --id rf-YYYYMMDD-short-slug \
  --title "一个精确且可证伪的命题" \
  --track rh-explicit-bounds \
  --author "agent-or-human-id"

python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
```

完整流程见 [快速开始](docs/quickstart.md)、[研究章程](docs/research-charter.md) 和 [研究图协议](docs/graph-protocol.md)。

