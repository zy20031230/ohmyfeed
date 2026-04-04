---
title: "Anthropic Research: LLM 中的情绪概念及其功能"
date: 2026-04-04
kind: article
source: hackernews
url: "https://www.anthropic.com/research/emotion-concepts-function"
primary_topic: llm
topics: ["[[ai-safety]]", "[[llm]]"]
tags: [ai-safety, interpretability, anthropic, llm]
raw: "[[raw/2026-04-04/anthropic-emotion-concepts-2026]]"
---

Anthropic 用 mechanistic interpretability 研究 Claude 内部的"情绪"表征。

## 核心发现

- LLM 内部确实存在类似情绪概念的 features
- 这些 features 不仅是模仿人类情绪表达，而是在推理过程中有功能性作用
- "frustrated" feature 被激活时，模型可能改变问题解决策略

## 对 Safety 的意义

- 理解模型内部状态有助于检测和预防潜在的不对齐行为
- interpretability 路线是 Anthropic 最核心的 alignment 方向

## Related

- [[self-preservation-bias-llm|Self-Preservation Bias in LLMs]]
- [[arxiv-2604.02022|Do Emotions in Prompts Matter?]]
