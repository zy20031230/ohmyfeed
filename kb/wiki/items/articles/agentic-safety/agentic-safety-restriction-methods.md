---
title: "Agentic Safety 限制方法综述：9 条技术路线"
date: 2026-03-11
kind: article
source: research-notes
url: ""
primary_topic: agentic-safety
topics: ["[[agentic-safety]]", "[[ai-safety]]", "[[agents]]"]
tags: [agentic-safety,restriction,guardrails,access-control,formal-verification,sandboxing,oversight]
raw: "[[raw/safety_agent/agentic_safety_restriction_methods_survey]]"
---

专门回答"当前研究到底是怎么限制 agent 的？"——从软性提示到可验证部署的 9 条技术路线。

## 9 条限制路线

1. **Runtime Guardrails** — 执行前/中拦截 agent 行为
2. **Ask-vs-Act / Human Oversight** — 关键时刻请示人类
3. **Least Privilege / Access Control** — 限制 agent 权限和工具
4. **Information Flow / Workflow Integrity** — 限制信息跨上下文传播
5. **Formal Specification / Temporal Constraints** — 形式化规则强制满足
6. **Verify-before-Commit / Rollback** — 副作用发生前验证，必要时回滚
7. **Sandboxing / Isolation / Context Partitioning** — 架构隔离
8. **Control Protocols for Untrusted Agents** — 把 agent 当不可信系统控制
9. **Trusted Execution / Auditable Deployment** — 证明安全机制真的运行了

## 演化链

`软性提示 → 外接 guardrail → 最小权限 → 信息流约束 → 形式化规则 → 事务与回滚 → 不可信 agent 控制 → 可验证部署`

## 核心洞察

限制方法整体向两个方向演进：
- **更强的约束保证**（从提示到形式化）
- **更深的系统集成**（从输出过滤到执行环境级别）

## Related

- [[agentic-safety-field-map|领域脉络图]]
- [[agentic-safety-final-survey|最终综述]]
- [[neutral-intent-agent-safety|中立意图安全]]
