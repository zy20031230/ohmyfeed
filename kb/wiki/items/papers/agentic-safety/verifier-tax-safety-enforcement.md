---
title: "The Verifier Tax: Runtime Safety Enforcement 拦住坏行为但破坏任务完成"
date: 2026-03-18
kind: paper
source: arxiv
url: "https://arxiv.org/abs/2603.19328"
primary_topic: agentic-safety
topics: ["[[agentic-safety]]", "[[ai-safety]]", "[[agents]]"]
tags: [verifier-tax,runtime-enforcement,safety-capability-gap,integrity-leak,recovery]
raw: "[[raw/2026-04-04/agentic-safety-external-perspectives]]"
---

研究 runtime safety enforcement 对 agent 端到端任务完成的影响，揭示**安全能力鸿沟**（Safety Capability Gap）。

## 核心发现

- Runtime safety 最高可拦截 **94%** 的不合规行为
- 但几乎从不转化为安全的目标达成（**SSR < 5%**）
- 高"不安全成功率"主要来自 **Integrity Leaks**——模型幻觉用户 ID 绕过认证
- 被阻止后的**恢复率极低**（21% → 接近 0%）
- 安全执行施加了显著的 **"验证税"**——增加对话长度和计算成本但不保证安全完成

## 为什么重要

这是对 runtime guardrails 路线最尖锐的批评：**拦住了坏行为但同时也破坏了好行为**。Agent 被阻止后不会绕道寻找安全的替代方案，而是卡死。这说明安全不能只靠外挂拦截器，agent 本身需要具备"被阻止后恢复"的能力。

## Related

- [[agentic-pressure-normative-drift|Agentic Pressure]] — 安全-效用张力
- [[agentic-safety-restriction-methods|限制方法综述]] — Runtime Guardrails 路线
