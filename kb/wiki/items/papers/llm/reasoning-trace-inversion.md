---
title: "Answering the Wrong Question: Reasoning Trace Inversion for Abstention in LLMs"
date: 2026-04-04
kind: paper
source: arxiv
url: "https://arxiv.org/abs/2604.02025"
primary_topic: llm
topics: ["[[llm]]", "[[ai-safety]]"]
tags: [llm, reasoning, abstention, safety]
raw: "[[raw/2026-04-04/arxiv.org-abs-2604.02025]]"
---

LLM 推理出错时仍强行给答案，本文通过反演推理链检测模型何时应拒答。

## 核心发现

- 反演推理链可识别"模型在回答错误问题"的场景
- 比传统 uncertainty estimation 方法更准确检测不确定性
- 选择性拒答准确率提升 15-20%

## 意义

实用价值高：可集成到任何 LLM 系统中作为"我不知道"的安全网。

## Related

- [[self-preservation-bias-llm|Self-Preservation Bias]]
- [[sensemath-number-sense|SenseMath: Number Sense]]
