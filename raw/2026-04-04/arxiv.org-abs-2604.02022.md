---
title: "ATBench: A Diverse and Realistic Trajectory Benchmark for Long-Horizon Agent Safety"
url: https://arxiv.org/abs/2604.02022
source_url: https://papers.cool/arxiv/cs.AI
source_type: arxiv
fetched_at: 2026-04-04T09:09:41.227546+00:00
note: "每天从 cs.AI 最新论文中挑选 10 篇最符合用户兴趣的内容（AI/LLM/Agent/Safety/RLHF）"
---

# ATBench: A Diverse and Realistic Trajectory Benchmark for Long-Horizon Agent Safety

**Authors**: Yu Li, Haoyu Luo, Yuejin Xie, Yuqian Fu, Zhonghao Yang et al. (13 authors)
**Categories**: cs.AI

## Abstract

Evaluating the safety of LLM-based agents is increasingly important because risks in realistic deployments often emerge over multi-step interactions rather than isolated prompts or final responses. Existing trajectory-level benchmarks remain limited by insufficient interaction diversity, coarse observability of safety failures, and weak long-horizon realism. We introduce ATBench, a trajectory-level benchmark for structured, diverse, and realistic evaluation of agent safety. ATBench organizes agentic risk along three dimensions: risk source, failure mode, and real-world harm. Based on this taxonomy, we construct trajectories with heterogeneous tool pools and a long-context delayed-trigger protocol that captures realistic risk emergence across multiple stages. The benchmark contains 1,000 trajectories (503 safe and 497 unsafe), averaging 9.01 turns and 3.95k tokens, with 1,954 invoked tools drawn from pools spanning 2,084 available tools. Data quality is supported by rule-based and LLM-based filtering plus full human audit. Experiments on frontier LLMs, open-source models, and specialized guard systems show that ATBench is challenging even for strong evaluators, while enabling taxonomy-stratified analysis, cross-benchmark comparison, and diagnosis of long-horizon failure patterns.

**PDF**: https://arxiv.org/pdf/2604.02022v1

## Outlinks

- https://arxiv.org/pdf/2604.02022v1
