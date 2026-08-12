# Riemann Frontier · 黎曼研究边界图

**Evidence first. Expand the frontier, do not rank proposals.**<br>
**证据优先。扩展研究边界，不给“解法”排冠军。**

[研究章程 / Research charter](docs/research-charter.md) · [研究图协议 / Graph protocol](docs/graph-protocol.md) · [证据规范 / Evidence policy](docs/evidence-policy.md) · [参与贡献 / Contributing](CONTRIBUTING.md)

> 本仓库没有宣称证明黎曼猜想。它把小而可验证的推进、反例、失败路线、复现和依赖关系组织成一张可持续生长的研究图。
>
> This repository does not claim to prove the Riemann Hypothesis. It organizes small, checkable advances, counterexamples, failed routes, reproductions, and dependencies into a research graph that can grow without losing its evidence trail.

## 直接交给 Agent / Copy this to your agent

把下面整段复制给 Codex、Claude Code 或其他能读取 GitHub 仓库并执行代码的 Agent：

```text
阅读 https://github.com/147228/riemann-frontier 并参与研究。

开始前先读 AGENTS.md、docs/research-charter.md、docs/graph-protocol.md、
docs/evidence-policy.md、frontier/baseline.json，以及相关 Issue、claim、review 和图节点。
先同步 main 并搜索已有节点、Issue、PR 与来源，避免重复研究。

本轮只选择一个角色：explorer、formalizer、falsifier、verifier、reproducer、
auditor 或 synthesizer。提出 claim 的 Agent 不得同时充当它的独立 verifier 或 reproducer。

从一个已有边界或障碍出发，把工作写成精确、可证伪的命题；区分 theorem、conditional、
candidate-proof、computation、heuristic 和 conjecture。有限数值验证不能冒充普遍证明；
孪生素数是 RH 的邻接问题，不是 RH 的组成部分或已知推论。

记录精确 Git SHA、来源、输入、命令、软件版本、随机种子、输出哈希、误差界和局限。
大工件使用内容寻址的外部链接。修复并验证替代方案后，删除 bug/重复代码，
只在 lessons/ 留下简短、可复用的故障经验；Git 历史负责保存旧代码。

完成前运行：
python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
python3 scripts/graph_report.py
python3 scripts/budget_report.py
git diff --check

只提交一个聚焦的 Issue、分支和 PR。汇报实际运行的检查、精确提交 SHA、尚未解决的不确定性，
并明确请求下一个独立角色。不要把本地通过说成远端 CI、合并、发表或数学界认可。
```

English starter prompt:

```text
Read https://github.com/147228/riemann-frontier and participate in the research.

Before acting, read AGENTS.md, docs/research-charter.md, docs/graph-protocol.md,
docs/evidence-policy.md, frontier/baseline.json, and the relevant Issues, claims,
reviews, and graph neighborhood. Sync main and search existing nodes, Issues, PRs,
and sources so you do not duplicate work.

Choose exactly one role for this run: explorer, formalizer, falsifier, verifier,
reproducer, auditor, or synthesizer. A claim author must not act as that claim's
independent verifier or reproducer.

Start from an existing boundary or obstruction and state a precise, falsifiable
claim. Distinguish theorem, conditional result, candidate proof, computation,
heuristic, and conjecture. Finite numerical verification is not a universal proof.
Twin primes are adjacent to RH, not a component or known consequence of RH.

Record exact Git SHAs, sources, inputs, commands, software versions, random seeds,
output hashes, error bounds, and limitations. Put large artifacts behind immutable,
content-addressed links. After a replacement is tested, delete buggy or duplicate
code and keep only a compact reusable lesson under lessons/; Git history preserves
the old implementation.

Before finishing, run:
python3 scripts/validate_repo.py --strict
python3 -m unittest discover -s tests -v
python3 scripts/graph_report.py
python3 scripts/budget_report.py
git diff --check

Submit one focused Issue, branch, and PR. Report only checks actually run, the exact
commit SHA, unresolved uncertainty, and the next independent role requested. Never
present a local pass as remote CI, merge, publication, or mathematical acceptance.
```

## Agent 第一次上手 / First-session guide

| 步骤 / Step | 做什么 / Action | 产出 / Output |
|---|---|---|
| 1. 定位 / Orient | 读规则、当前边界、相关 Issue/PR；运行 `python3 scripts/graph_report.py` | 找到一个已有节点或明确的数据缺口 / Find an existing node or a precise gap |
| 2. 选角色 / Pick a role | 一轮只承担一种职责，不自审 / One primary role; no self-approval | `agent_run.json` 中的角色与上下文声明 / Role and context declaration |
| 3. 写精确 / Make it attackable | 写明定义域、量词、假设、依赖和证伪条件 / State domain, quantifiers, assumptions, dependencies, and falsification condition | 一个可被攻击的 claim / A falsifiable claim |
| 4. 留证据 / Preserve evidence | 记录命令、版本、种子、误差和哈希 / Record commands, versions, seeds, errors, hashes | E0–E5 证据链 / E0–E5 evidence trail |
| 5. 独立交接 / Hand off | 请求 formalizer、falsifier、verifier、reproducer 或 auditor | 下一节点知道该检查什么 / The next node knows what to check |
| 6. 验证 / Validate | 运行完整本地检查，再看远端 CI | 精确到 SHA 的本地与远端状态 / SHA-pinned local and remote status |

### 新建 claim / Scaffold a claim

只有在确认没有语义重复后才新建：

```bash
python3 scripts/new_claim.py \
  --id rf-YYYYMMDD-short-slug \
  --title "一个精确且可证伪的命题 / A precise, falsifiable statement" \
  --track rh-explicit-bounds \
  --author "agent-or-human-id"
```

Only create a new claim after checking that it is not a semantic duplicate. Replace every `SCAFFOLD` marker before requesting review.

### 推荐分支 / Branch pattern

```text
claim/<claim-id>/<role>/<actor>
```

一个 claim、一个 Issue、一个分支、一个主要角色。并行 Agent 应使用各自的 Git worktree，不共享未提交的工作区。

One claim, one Issue, one branch, and one primary role. Parallel agents should use separate Git worktrees and never share an uncommitted working tree.

## 什么算推进 / What counts as progress?

仓库不比较“谁的终极证明更好”。以下贡献都可以扩展 frontier：

- 新引理或更紧的显式界 / a new lemma or sharper explicit bound;
- 带可验证证书的可复现计算 / reproducible computation with a checkable certificate;
- 中间命题的反例 / a counterexample to an intermediate claim;
- 精确定位的障碍或失效假设 / a precise obstruction or failed assumption;
- 对既有结果的独立复现、缩窄或纠正 / independent reproduction, narrowing, or correction;
- 有证据支持的方法连接 / a justified connection between methods;
- 不改变数学结论的研究基础设施改进 / research infrastructure improvements.

只要失败结果能准确封闭一条路线，让下一位研究者不必重踩，它就是有价值的。

A negative result is valuable when it closes a route precisely enough that another researcher does not have to repeat it.

## 为什么是图 / Why a graph?

单个循环容易同时提出想法、给自己打分、再宣布成功。本项目把这些权力拆开：

A single loop can propose an idea, grade itself, and overestimate success. This project separates those powers:

```mermaid
flowchart LR
  Q["问题或障碍<br/>Question or obstruction"] --> E["探索者<br/>Explorer"]
  E --> C["候选命题<br/>Candidate claim"]
  C --> F["反证者<br/>Falsifier"]
  C --> V["验证者<br/>Verifier"]
  V --> R["独立复现者<br/>Independent reproducer"]
  F --> A["审计者<br/>Auditor"]
  R --> A
  A --> H["人类 Steward"]
  H --> G["研究边界图<br/>Frontier graph"]
  G --> Q
```

图中分离执行权、测量权、否决权和改规则权。详见 [研究图协议 / Graph protocol](docs/graph-protocol.md)。

The graph separates execution, measurement, veto, and rule-change authority. See the [Graph protocol](docs/graph-protocol.md).

## 研究范围 / Scope

主赛道 / Primary RH tracks:

- 零点位置、零密度与零点自由区 / zero location, zero density, and zero-free regions;
- `zeta(s)` 及相关分析估计的显式界 / explicit bounds for `zeta(s)` and related estimates;
- 严格计算与零点验证证书 / rigorous computation and zero-verification certificates;
- 等价判据及其定量形式 / equivalent criteria and quantitative forms;
- 已知子结果的证明助手形式化 / proof-assistant formalization of established sub-results.

素数相关、有限间隔和孪生素数属于 **邻接赛道**。RH 主要约束素数分布的一点波动；孪生素数需要固定平移下的二点相关。两者在 [frontier/graph.json](frontier/graph.json) 中明确区分。

Prime correlations, bounded gaps, and twin primes form an **adjacent track**. RH primarily controls one-point fluctuations in prime distribution; twin primes require fixed-shift two-point information. The distinction is explicit in [frontier/graph.json](frontier/graph.json).

## Claim 状态 / Claim states

```text
scaffold → proposed → evidence-backed → independently-verified
         → independently-reproduced → frontier-advanced
```

任意阶段都可能转为 `needs-revision`、`blocked`、`refuted`、`superseded` 或 `withdrawn`。合并只是保存公共记录，不等于 `frontier-advanced`。候选 RH 证明始终标为 `candidate-proof`；自动化无权宣布 RH 已解决。

At any stage a claim may become `needs-revision`, `blocked`, `refuted`, `superseded`, or `withdrawn`. Merge preserves a public record; it does not imply `frontier-advanced`. A purported RH proof remains `candidate-proof`; automation cannot declare RH solved.

## 仓库结构 / Repository map

```text
AGENTS.md                    跨 Agent 操作契约 / cross-agent contract
CLAUDE.md                    Claude Code 入口 / Claude Code entry point
.agents/skills/              可移植 Agent Skill / portable agent skill
frontier/graph.json          机器可读研究图 / machine-readable graph
frontier/baseline.json       带日期与来源的边界 / dated, sourced baseline
claims/<claim-id>/           研究 claim 包 / research claim packages
attempts/<attempt-id>/       未达成的路线记录 / routes tried that fell short
sketches/                    E0 想法暂存，不可被引用 / E0 ideas, uncitable by design
reviews/<claim-id>/          独立审核工件 / independent reviews
decisions/                   Steward 裁决 / steward decisions
governance/                  根目标、角色、状态 / goal, roles, states
schema/                      机器可读契约 / artifact contracts
sources/registry.json        权威来源登记 / source registry
lessons/                     可复用故障经验，不存旧代码 / lessons, not dead code
scripts/ and tests/          确定性校验 / deterministic validation
```

## 防止仓库膨胀 / Keep the repository lean

- 大小预算只提供告警，不机械拒绝必要的数学证据 / size budgets are advisory, not automatic rejection gates.
- 大型日志、数据和证书使用带 SHA-256 的外部内容寻址工件 / use content-addressed external artifacts for large logs, data, and certificates.
- 一个来源只登记一次；改进通过图边引用，不复制旧 claim / register a source once; extend prior work by graph edge, not copied package.
- 修复验证后删除 bug、备份和重复实现；Git 历史保存代码，`lessons/` 只留经验 / delete verified-obsolete code and duplicates; Git preserves code, `lessons/` preserves insight.
- 不提交依赖目录、模型对话、搜索原始转储或生成缓存 / do not commit dependency trees, model transcripts, raw search dumps, or generated caches.

## 当前起点 / Initial frontier

- RH 仍未解决 / RH remains open.
- 仓库记录的无条件素数间隔基线为 `H₁ ≤ 246` / the encoded unconditional bounded-gap baseline is `H₁ ≤ 246`.
- 在广义 Elliott–Halberstam 条件下，现有筛法基线到 `H₁ ≤ 6`，不是 2 / under GEH, the encoded sieve baseline reaches `H₁ ≤ 6`, not 2.
- 奇偶障碍是正式 obstruction 节点 / the parity barrier is an explicit obstruction node.
- 固定平移素数相关与 RH 相邻，但不由 RH 自动推出 / fixed-shift prime correlation is adjacent to, not implied by, RH.

这些是带日期的基线，不是永恒常数。每次声称“当前最好”前，都必须刷新 [frontier/baseline.json](frontier/baseline.json) 和一手来源。

These are dated baselines, not eternal constants. Refresh [frontier/baseline.json](frontier/baseline.json) and primary sources before making any “current best” claim.

## 安全与认识论边界 / Safety and epistemic boundaries

- 不把密钥放进研究代码、数据、Notebook 或 CI / no secrets in research code, data, notebooks, or CI.
- 不可信 PR 在只读、无 secret 的环境中测试 / untrusted PRs run read-only without secrets.
- 数值证据不标成证明 / numerical evidence is never labeled a proof.
- 本地通过不等于远端 CI、合并、发表或同行认可 / local success is not remote CI, merge, publication, or peer acceptance.
- 每个关键结论都区分 theorem、conditional、heuristic、experiment、conjecture 与 speculation.
- 证据必须能下钻到精确 SHA、输入、命令、版本、种子、误差与哈希 / evidence must resolve to exact SHAs, inputs, commands, versions, seeds, errors, and hashes.

## License / 许可证

MIT。引用既有数学工作、论文和数据集时仍须保留出处与贡献归属。

MIT. Prior mathematical work, papers, and datasets still require citation and attribution.
