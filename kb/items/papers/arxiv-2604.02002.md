---
title: "ATBench: A Diverse and Realistic Trajectory Benchmark for Long-Horizon Agent Safety"
date: 2026-04-04
source: arxiv
url: "https://arxiv.org/abs/2604.02002"
tags: [ai-safety, agent, benchmark, evaluation]
topics: [[[ai-safety]], [[agents]]]
---

现有 Agent 安全评估只测短期单步行为，本文提出覆盖长期多轮交互的安全 benchmark。

## 核心发现

- Agent 在长链任务中安全性显著下降（比短期任务差 20-40%）
- 危险行为往往在多步交互中逐步"滑坡"，单步检测难以发现
- 覆盖 permission escalation、data leakage、goal hijacking 等多种场景

## 意义

对构建可靠 Agent 系统有直接参考：需要长期安全监控而非仅入口检查。

## Related

- [[arxiv-2604.02174|Self-Preservation Bias in LLMs]]
- [[arxiv-2604.02029|Memory Forgetting for AI Agents]]
