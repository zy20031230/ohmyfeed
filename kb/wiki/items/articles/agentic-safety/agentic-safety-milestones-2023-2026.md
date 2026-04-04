---
title: "Agentic Safety 里程碑工作：2023-2026 演进四阶段"
date: 2026-03-11
kind: article
source: research-notes
url: ""
primary_topic: agentic-safety
topics: ["[[agentic-safety]]", "[[ai-safety]]", "[[agents]]"]
tags: [agentic-safety,milestones,history,prompt-injection,benchmark,guardrails]
raw: "[[raw/safety_agent/agentic_safety_since_2023_milestones]]"
---

从 2023 年到 2026 年，Agentic Safety 的四个演进阶段和各阶段代表性里程碑。

## 四阶段演进

1. **2023 — 问题提出**：社区意识到 LLM 接入工具后传统安全假设失效
2. **2024 — 攻击面暴露**：prompt injection、间接指令污染、恶意任务执行集中浮出
3. **2024H2-2025 — 系统化评测**：标准基准、轨迹级防护、可复现对比
4. **2025H2-2026 — 形式化与可验证**：时序约束、早期干预、可信部署

## 核心判断

> Agentic safety 的关注点已从"模型会不会说出危险内容"转向"agent 会不会在真实环境中做出危险动作，以及我们能否及时发现、约束、验证和审计这些动作"。

## 关键问题演进

- 非可信数据会不会变成隐藏指令？
- Agent 会不会把语言能力转化成真实世界行动能力？
- 如何从系统层面限制 agent 权限？
- 如何证明安全机制真的被执行了？

## Related

- [[agentic-safety-field-map|领域脉络图]]
- [[agentic-safety-recent-90-days|近 90 天进展]]
- [[agentic-safety-restriction-methods|限制方法综述]]
