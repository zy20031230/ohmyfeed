---
title: "SenseMath: Do LLMs Have Number Sense?"
date: 2026-04-04
kind: paper
source: arxiv
url: "https://arxiv.org/abs/2604.01988"
primary_topic: llm
topics: ["[[llm]]"]
tags: [llm, reasoning, math, evaluation]
raw: "[[raw/2026-04-04/arxiv.org-abs-2604.01988]]"
---

LLM 能计算但是否有"数字直觉"？本文用 4800 题的 benchmark 测试。

## 核心发现

- 被提示时 LLM 能用数学捷径（准确率 +15%），但自发使用率 <40%
- 模型有"程序性流畅"但缺乏"结构理解"——知道怎么做但不知道何时该做
- 无法判断捷径何时适用，也无法从零生成利用捷径的题目

## 意义

揭示 LLM 推理的根本局限：表面能力 ≠ 深层理解。对 LLM 可靠性评估有参考价值。

## Related

- [[reasoning-trace-inversion|Reasoning Trace Inversion]]
