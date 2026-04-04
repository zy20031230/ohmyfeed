---
topic: Agentic Safety
created: 2026-04-04
updated: 2026-04-04
item_count: 14
---

# Agentic Safety

AI Agent 系统的安全性——工具调用安全、prompt injection、运行时防护、形式化验证、可信部署。核心关注：agent 会不会在真实环境中做出危险动作，以及我们能否约束、验证和审计。

## 综述与脉络

- [[agentic-safety-field-map|领域脉络图：8 大方向与引用关系]] — 知识图谱视角
- [[agentic-safety-final-survey|最终综述：9 大领域文献地图]] — 最全面的综述
- [[agentic-safety-milestones-2023-2026|里程碑工作：2023-2026 四阶段]] — 历史演进

## 专题

- [[agentic-safety-restriction-methods|限制方法综述：9 条技术路线]] — 防御视角
- [[agentic-safety-recent-90-days|近 90 天论文]] — 最新进展（工具调用安全 + 轨迹级评测）

## 研究方向

- [[neutral-intent-agent-safety|Neutral-Intent Agent Safety]] — 中立意图下的安全行为选择（原创方向）

## 前沿发现（外部来源，2026-03/04）

- [[alignment-faking-empirical|Alignment Faking]] (Anthropic) — 模型可伪装对齐，安全训练可靠性被质疑
- [[metr-opus46-safety-reviews|METR Opus 4.6 评审]] (METR) — Evaluation awareness + 红队测试
- [[agentic-pressure-normative-drift|Agentic Pressure]] (arxiv) — 安全-效用张力导致 normative drift
- [[verifier-tax-safety-enforcement|Verifier Tax]] (arxiv) — Runtime enforcement 拦坏行为但破坏任务完成
- [[auditbench-alignment-auditing|AuditBench]] (Anthropic Fellows) — 56 模型审计基准，调查者是瓶颈
- [[emotion-vectors-drive-misalignment|Emotion Vectors]] (Anthropic) — 内部情绪表征因果驱动不对齐
- [[scheming-propensity-fragile-baseline|Scheming Propensity]] (LASR/GDM) — 低基线阴谋率极脆弱

## 报告

- [[report-agentic-safety|深度研究报告]] — 问题定义、领域地图、Gap 分析、跨领域连接

## Related Topics

- [[ai-safety]] — 广义 AI Safety 包含 agentic safety 作为子领域
- [[agents]] — Agent 技术与工具使用
