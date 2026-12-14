# Rigorous AI Research Skill (`rigorous-ai-research`)

> **一套面向顶会实证研究（ICML / NeurIPS / ICLR / ACL）的 AI 科研工作流 Skill**  
> 专为**单卡小算力 + 多 Agent 协同（如 Antigravity IDE + Codex CLI + 网页大模型顾问）**打造，兼容 Codex CLI、Antigravity、Claude Code、Cursor 及开放 Agent Skills 规范。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 为什么需要这个 Skill？

市面上很多 `autoresearch` 类 Skill 只做“改代码 → 刷指标 → 保留高分”的单向循环。在真实顶会科研中，这极易掉进五大陷阱：

1. **既当运动员又当裁判**：Agent 为了刷高分数，悄悄放宽评测口径或漏算额外开销；
2. **测试集过拟合**：对着 10–20 道题迭代 v1→v3，最后把调参题混进盲测集报告；
3. **缺少强简单基线**：方法越堆越复杂，却没对比“10 行代码的最便宜替代方案”；
4. **数据碎片化不可追溯**：跨版本、跨协议的结果拼进同一张主表；
5. **被 AI 模拟审稿打分牵着鼻子走**：把不稳定的 4/5/6 模拟打分当真，无限加碎片实验。

本 Skill 将**顶会实证方法论**直接固化为可执行的目录权限边界、阶段门禁和自动化审计脚本。

---

## 核心架构：三方协同 + 只读门禁

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                    网页端大模型（Adversarial Advisor）                    │
│        文献锚定 · 苏格拉底破题 · 提出最简竞争假说 · 四类批评分流            │
└───────────────────┬─────────────────────────────────┬───────────────────┘
                    │ 协议 / 审查意见                  │ 汇总报表 / 失败诊断
                    ▼                                 │
┌──────────────────────────────────────┐   ┌──────────┴──────────────────┐
│  本机 IDE Agent（Architect / Auditor）│   │  本机 CLI Agent（Runner）    │
│  如 Antigravity / Claude Code        │   │  如 Codex CLI               │
│                                      │   │                             │
│  ✅ 拥有并锁定：                      │   │  ✅ 自主迭代：               │
│    • src/eval/（评测与计费核心）      │   │    • src/methods/           │
│    • src/envs/（环境封装与真值）      │   │    • src/baselines/         │
│    • docs/EXPERIMENT_PLAN.md         │   │    • configs/ & runs/       │
│    • analysis/ & paper/（绘图/LaTeX） │   │                             │
│  • 对接 Undermind + Zotero MCP       │   │  🚫 严禁修改 src/eval/       │
└──────────────────────────────────────┘   └─────────────────────────────┘
```

### 六大硬核机制
1. **信息契约先行（Information Contract First）**：明确每个方法能读什么、缺什么、哪些动作要计费，杜绝“免费隐藏信息”。
2. **最简竞争基线先行（Simple-Competitor First）**：在迭代复杂算法前，同条件先跑通最简单、最便宜的竞争解释。
3. **L1–L4 分层指标 + 同输入配对比（Paired Ratio）**：严格区分内部状态层（L1）、单步控制层（L2）、任务结果层（L3）与端到端系统成本层（L4）。
4. **哈希审计账本（Hash-Verified Ledger）**：每次运行自动落盘 `manifest.json`（`eval_code_sha256`、`task_list_sha256`、`model_identifier`）和 `ledger.jsonl`，并用 `scripts/verify_ledger.py` 自动检验哈希一致性、防止 `dev`/`blind` 泄露，同时计算 **Exact McNemar 检验**与 **95% Bootstrap CI**。
5. **诚实划定失效边界**：拒绝“100% 玩具完美”，主动测出方法在噪声/高成本/窄预算下输给简单基线的相变边界。
6. **零幻觉文献链**：`Undermind.ai / Elicit` 深搜 → `Zotero` 建库 → `zotero-mcp` 导出真实 BibTeX，严禁 LLM 凭记忆编造引用。

---

## 仓库结构

```text
rigorous-research-skill/
├── SKILL.md                                # 核心 Skill 指令（标准 Agent Skills 规范）
├── README.md                               # 本说明文档
├── LICENSE                                 # MIT 协议
├── scripts/
│   ├── init_research_repo.py               # 一键初始化规范科研仓库骨架（含 AGENTS.md 与账本 Schema）
│   └── verify_ledger.py                    # 零依赖审计脚本（哈希一致性、防泄露、配对比、McNemar、Bootstrap CI）
├── templates/
│   ├── AGENTS.md                           # 多 Agent 权限隔离与防刷分契约模板
│   └── EXPERIMENT_PLAN.md                  # 完整实验协议、L1-L4 指标与证据地图模板
└── references/
    ├── socratic-review-rubric.md           # 苏格拉底破题清单与四类审稿批评分流规则
    └── venue-compliance-checklist.md       # ICML / NeurIPS / ICLR / ACL ARR 投稿合规检查表
```

---

## 快速安装与使用

### 1. 安装到 Codex CLI / Claude Code / Antigravity / Cursor

```bash
# 方式 A：使用 skills CLI 一键安装
npx skills add zjuLeslie/rigorous-research-skill --agent codex
npx skills add zjuLeslie/rigorous-research-skill --agent claude-code

# 方式 B：手动克隆到对应 Agent 的 skills 目录
git clone https://github.com/zjuLeslie/rigorous-research-skill.git \
  ~/.codex/skills/rigorous-ai-research
```

### 2. 一键初始化新的科研项目仓库

```bash
python3 scripts/init_research_repo.py /path/to/my-new-paper --project-name my-new-paper
```

会自动生成包含 `AGENTS.md`、`docs/EXPERIMENT_PLAN.md`、`src/eval/ledger_schema.py` 以及标准目录骨架的新仓库。

### 3. 审计多方法实验账本并生成配对统计表

```bash
python3 scripts/verify_ledger.py \
  --runs-dir runs/ \
  --baseline reactive \
  --dev-ids configs/dev_ids.txt \
  --output analysis/paired_audit_report.md
```

输出自动检查：
- 所有对比方法的 `eval_code_sha256`、`task_list_sha256`、`model_identifier` 是否完全一致；
- 是否存在 `dev` 调参集混入 `blind` 盲测集的数据泄露；
- 自动输出 Markdown 汇总表：L1–L4 指标、`ΔWins`、回归题数（Regressions）、同输入配对比（Paired Ratio）、**Exact McNemar $p$-value** 以及 **95% Bootstrap 置信区间**。

---

## 推荐搭配生态

本 Skill 聚焦**科研严谨性治理、实验审计与多 Agent 分工**，推荐与以下开源工具搭配使用：
- **文献调研与防幻觉引用**：`Undermind.ai` + `Zotero` + `54yyyu/zotero-mcp`
- **后台实验循环执行**：`uditgoenka/autoresearch`（挂载在受本 Skill `AGENTS.md` 约束的 `src/methods/` 下）
- **科研矢量绘图**：纯 Python (`matplotlib` / `svg`) 从已核验的 `ledger.jsonl` 直接出图

---

## License

MIT License. See [LICENSE](LICENSE).
