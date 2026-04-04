---
title: "VISTA: Visualization of Token Attribution via Efficient Analysis"
url: https://arxiv.org/abs/2604.02217
source_url: https://papers.cool/arxiv/cs.AI
source_type: arxiv
fetched_at: 2026-04-04T09:09:41.227472+00:00
note: "每天从 cs.AI 最新论文中挑选 10 篇最符合用户兴趣的内容（AI/LLM/Agent/Safety/RLHF）"
---

# VISTA: Visualization of Token Attribution via Efficient Analysis

**Authors**: Syed Ahmed, Bharathi Vokkaliga Ganesh, Jagadish Babu P, Karthick Selvaraj, Praneeth Talluri et al. (11 authors)
**Categories**: cs.AI, cs.CL

## Abstract

Understanding how Large Language Models (LLMs) process information from prompts remains a significant challenge. To shed light on this "black box," attention visualization techniques have been developed to capture neuron-level perceptions and interpret how models focus on different parts of input data. However, many existing techniques are tailored to specific model architectures, particularly within the Transformer family, and often require backpropagation, resulting in nearly double the GPU memory usage and increased computational cost. A lightweight, model-agnostic approach for attention visualization remains lacking. In this paper, we introduce a model-agnostic token importance visualization technique to better understand how generative AI systems perceive and prioritize information from input text, without incurring additional computational cost. Our method leverages perturbation-based strategies combined with a three-matrix analytical framework to generate relevance maps that illustrate token-level contributions to model predictions. The framework comprises: (1) the Angular Deviation Matrix, which captures shifts in semantic direction; (2) the Magnitude Deviation Matrix, which measures changes in semantic intensity; and (3) the Dimensional Importance Matrix, which evaluates contributions across individual vector dimensions. By systematically removing each token and measuring the resulting impact across these three complementary dimensions, we derive a composite importance score that provides a nuanced and mathematically grounded measure of token significance. To support reproducibility and foster wider adoption, we provide open-source implementations of all proposed and utilized explainability techniques, with code and resources publicly available at https://github.com/Infosys/Infosys-Responsible-AI-Toolkit

**PDF**: https://arxiv.org/pdf/2604.02217v1
**Comment**: 12 pages, 3 figures

## Outlinks

- https://arxiv.org/pdf/2604.02217v1
