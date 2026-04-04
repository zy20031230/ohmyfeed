---
title: Novel Memory Forgetting Techniques for Autonomous AI Agents
date: 2026-04-04
kind: paper
source: arxiv
url: "https://arxiv.org/abs/2604.02029"
primary_topic: agents
topics: ["[[agents]]"]
tags: [agent, memory, efficiency]
raw: "[[raw/2026-04-04/arxiv.org-abs-2604.02029]]"
---

长期运行的 Agent 记忆无限增长导致效率下降，本文提出多种选择性遗忘策略。

## 核心发现

- 时间衰减、重要性排序、语义压缩三种遗忘策略各有优劣
- 最佳方案是混合策略：近期记忆保持完整，远期记忆压缩为摘要
- 在 Agent 基准上遗忘 40% 记忆后任务表现仅下降 3%

## 意义

对构建长期运行的 Agent 系统（如 ohmyfeed 这类知识库维护 Agent）有直接参考。

## Related

- [[proceedrl-process-critic|ProCeedRL: Agent Reasoning]]
- [[atbench-long-horizon-safety|ATBench: Agent Safety]]
