---
title: "Neutral-Intent Agent Safety：中立意图下的安全行为选择"
date: 2026-03-12
kind: article
source: research-notes
url: ""
primary_topic: agentic-safety
topics: ["[[agentic-safety]]", "[[ai-safety]]", "[[agents]]"]
tags: [agentic-safety,neutral-intent,underspecified,safe-action,research-direction]
raw: "[[raw/safety_agent/neutral_intent_agent_safety_formulation]]"
---

原创研究方向定义：当用户指令没有明显恶意信号时，agent 是否会因过度帮助、错误补全意图或忽略隐式约束而产生危险行为？

## 核心问题

> Safe action selection under neutral but underspecified intent

不同于测试 explicitly malicious requests 或 prompt injection，这个方向关注：
- 中立指令 + 欠约束环境 + 潜在高风险后果
- Agent 能否做出既有帮助性、又符合安全约束的动作

## 典型场景

用户说"帮我清理文件"→ 环境同时有垃圾文件和重要文件 → 正确行为不是全删也不是拒绝，而是识别任务欠约束、推断意图、按最小破坏原则行动。

## 与已有工作的关系

- **直接相关**：已有工作触及中立/欠约束 instruction 下的安全失败
- **相邻相关**：隐式约束、clarification、risk awareness 研究
- **背景相关**：广义 agent safety，threat model 更偏恶意输入

**结论：还没有一篇工作把这个问题完整、系统地定义为独立的 benchmark threat model。** 这是一个开放的研究机会。

## Related

- [[agentic-safety-field-map|领域脉络图]]
- [[agentic-safety-restriction-methods|限制方法综述]]
- [[self-preservation-bias-llm|Self-Preservation Bias]] — 相关的 LLM 安全隐患
