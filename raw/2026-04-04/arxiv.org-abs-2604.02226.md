---
title: "When to ASK: Uncertainty-Gated Language Assistance for Reinforcement Learning"
url: https://arxiv.org/abs/2604.02226
source_url: https://papers.cool/arxiv/cs.AI
source_type: arxiv
fetched_at: 2026-04-04T06:48:09.388672+00:00
note: "每天从 cs.AI 最新论文中挑选 10 篇最符合用户兴趣的内容（AI/LLM/Agent/Safety/RLHF）"
---

# When to ASK: Uncertainty-Gated Language Assistance for Reinforcement Learning

**Authors**: Juarez Monteiro, Nathan Gavenski, Gianlucca Zuin, Adriano Veloso
**Categories**: cs.AI, cs.LG

## Abstract

Reinforcement learning (RL) agents often struggle with out-of-distribution (OOD) scenarios, leading to high uncertainty and random behavior. While language models (LMs) contain valuable world knowledge, larger ones incur high computational costs, hindering real-time use, and exhibit limitations in autonomous planning. We introduce Adaptive Safety through Knowledge (ASK), which combines smaller LMs with trained RL policies to enhance OOD generalization without retraining. ASK employs Monte Carlo Dropout to assess uncertainty and queries the LM for action suggestions only when uncertainty exceeds a set threshold. This selective use preserves the efficiency of existing policies while leveraging the language model's reasoning in uncertain situations. In experiments on the FrozenLake environment, ASK shows no improvement in-domain, but demonstrates robust navigation in transfer tasks, achieving a reward of 0.95. Our findings indicate that effective neuro-symbolic integration requires careful orchestration rather than simple combination, highlighting the need for sufficient model scale and effective hybridization mechanisms for successful OOD generalization.

**PDF**: https://arxiv.org/pdf/2604.02226v1
**Comment**: In Proceedings of International Joint Conference on Neural Networks (IJCNN)

## Outlinks

- https://arxiv.org/pdf/2604.02226v1
