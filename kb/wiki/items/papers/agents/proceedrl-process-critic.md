---
title: "ProCeedRL: Process Critic with Exploratory Demonstration RL for LLM Agentic Reasoning"
date: 2026-04-04
kind: paper
source: arxiv
url: "https://arxiv.org/abs/2604.02006"
primary_topic: agents
topics: ["[[agents]]", "[[llm]]"]
tags: [llm, agent, rl, reasoning]
raw: "[[raw/2026-04-04/arxiv.org-abs-2604.02006]]"
---

LLM Agent 在多步推理中缺乏中间过程质量评估，本文引入 Process Critic + RL 方案。

## 核心发现

- 传统 outcome-only RL 只看最终结果，忽略推理路径质量
- Process Critic 对每步推理给出细粒度反馈，大幅减少错误累积
- 在 Agent 基准（WebShop、ALFWorld）上显著优于 baseline

## 意义

为 Agent 训练提供新范式：不仅奖励正确结果，更要奖励正确的思考过程。

## Related

- [[atbench-long-horizon-safety|ATBench: Agent Safety]]
- [[memory-forgetting-agents|Memory Forgetting for AI Agents]]
