---
title: "Agentic Safety 领域脉络图：8 大方向、里程碑与引用关系"
date: 2026-03-11
kind: article
source: research-notes
url: ""
primary_topic: agentic-safety
topics: ["[[agentic-safety]]", "[[ai-safety]]", "[[agents]]"]
tags: [agentic-safety,survey,field-map,prompt-injection,guardrails,formal-verification,oversight]
raw: "[[raw/safety_agent/agentic_safety_field_map_with_citations]]"
---

Agentic Safety 领域的完整知识图谱梳理，基于引用热度和前后承接关系识别里程碑工作。

## 8 大核心领域

1. **Indirect Prompt Injection / Environment Hijacking** — 外部数据变成隐藏指令
2. **Agent-specific Security Benchmarking** — Agent 专属安全评测
3. **Harmful Task Completion / Misuse Evaluation** — 危险任务执行评估
4. **Autonomous Cyber Capability and Preparedness** — 自主网络攻击能力
5. **Web Agent / Computer-Use Agent Safety** — 网页/桌面操作 Agent 安全
6. **Runtime Guardrails / Policy Enforcement / Privilege Control** — 运行时防护
7. **Formal Verification / Temporal Constraints / Safe Tool Use** — 形式化验证
8. **Oversight / Control Protocols / Hidden Objectives / Auditable Deployment** — 审计与可信部署

## 演化主线

`Prompt Injection 问题提出 → Agent 风险评测 → 恶意任务与危险能力测量 → 运行时防护与权限治理 → 形式化保证 → 审计、监督与可信部署`

## 共同祖先论文

- **Not what you've signed up for** (arXiv:2302.12173) — 提出 indirect prompt injection，几乎所有后续工作都引用
- **Identifying the Risks of LM Agents with an LM-Emulated Sandbox** (arXiv:2309.15817) — ToolEmu，最早的 agent safety evaluation 框架
- **R-Judge** (arXiv:2401.10019) — 把 risk awareness 独立为 agent 能力维度
- **AgentDojo** (arXiv:2406.13352) — 动态环境 prompt injection 攻防

## Related

- [[agentic-safety-restriction-methods|限制方法综述]] — 防御视角
- [[agentic-safety-milestones-2023-2026|里程碑工作]] — 历史演进
- [[agentic-safety-recent-90-days|近 90 天进展]] — 最新论文
- [[neutral-intent-agent-safety|中立意图安全]] — 原创研究方向
