---
title: "ProCeedRL: Process Critic with Exploratory Demonstration Reinforcement Learning for LLM Agentic Reasoning"
url: https://arxiv.org/abs/2604.02006
source_url: https://papers.cool/arxiv/cs.AI
source_type: arxiv
fetched_at: 2026-04-04T06:48:09.388721+00:00
note: "每天从 cs.AI 最新论文中挑选 10 篇最符合用户兴趣的内容（AI/LLM/Agent/Safety/RLHF）"
---

# ProCeedRL: Process Critic with Exploratory Demonstration Reinforcement Learning for LLM Agentic Reasoning

**Authors**: Jingyue Gao, Yanjiang Guo, Xiaoshuai Chen, Jianyu Chen
**Categories**: cs.AI

## Abstract

Reinforcement Learning (RL) significantly enhances the reasoning abilities of large language models (LLMs), yet applying it to multi-turn agentic tasks remains challenging due to the long-horizon nature of interactions and the stochasticity of environmental feedback. We identify a structural failure mode in agentic exploration: suboptimal actions elicit noisy observations into misleading contexts, which further weaken subsequent decision-making, making recovery increasingly difficult. This cumulative feedback loop of errors renders standard exploration strategies ineffective and susceptible to the model's reasoning and the environment's randomness. To mitigate this issue, we propose ProCeedRL: Process Critic with Explorative Demonstration RL, shifting exploration from passive selection to active intervention. ProCeedRL employs a process-level critic to monitor interactions in real time, incorporating reflection-based demonstrations to guide agents in stopping the accumulation of errors. We find that this approach significantly exceeds the model's saturated exploration performance, demonstrating substantial exploratory benefits. By learning from exploratory demonstrations and on-policy samples, ProCeedRL significantly improves exploration efficiency and achieves superior performance on complex deep search and embodied tasks.

**PDF**: https://arxiv.org/pdf/2604.02006v1

## Outlinks

- https://arxiv.org/pdf/2604.02006v1
