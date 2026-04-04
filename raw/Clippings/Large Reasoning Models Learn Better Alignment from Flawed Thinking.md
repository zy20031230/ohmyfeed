---
title: "Large Reasoning Models Learn Better Alignment from Flawed Thinking"
source: "https://arxiv.org/abs/2510.00938"
author:
  - "[[ShengYun Peng]]"
  - "[[Eric Smith]]"
  - "[[Ivan Evtimov]]"
  - "[[Song Jiang]]"
  - "[[Pin-Yu Chen]]"
  - "[[Hongyuan Zhan]]"
  - "[[Haozhu Wang]]"
  - "[[Duen Horng Chau]]"
  - "[[Mahesh Pasupuleti]]"
  - "[[Jianfeng Chi]]"
published:
created: 2026-04-04
description: "Abstract page for arXiv paper 2510.00938: Large Reasoning Models Learn Better Alignment from Flawed Thinking"
tags:
  - "clippings"
---
## Title:Large Reasoning Models Learn Better Alignment from Flawed Thinking

[View PDF](https://arxiv.org/pdf/2510.00938)

> Abstract:Large reasoning models (LRMs) "think" by generating structured chain-of-thought (CoT) before producing a final answer, yet they still lack the ability to reason critically about safety alignment and are easily biased when a flawed premise is injected into their thought process. We propose RECAP (Robust Safety Alignment via Counter-Aligned Prefilling), a principled reinforcement learning (RL) method for post-training that explicitly teaches models to override flawed reasoning trajectories and reroute to safe and helpful responses. RECAP trains on a mixture of synthetically generated counter-aligned CoT prefills and standard prompts, requires no additional training cost or modifications beyond vanilla reinforcement learning from human feedback (RLHF), and substantially improves safety and jailbreak robustness, reduces overrefusal, and preserves core reasoning capability -- all while maintaining inference token budget. Extensive analysis shows that RECAP-trained models engage in self-reflection more frequently and remain robust under adaptive attacks, preserving safety even after repeated attempts to override their reasoning.

| Subjects: | Machine Learning (cs.LG) |
| --- | --- |
| Cite as: | [arXiv:2510.00938](https://arxiv.org/abs/2510.00938) \[cs.LG\] |
|  | (or [arXiv:2510.00938v1](https://arxiv.org/abs/2510.00938v1) \[cs.LG\] for this version) |
|  | [https://doi.org/10.48550/arXiv.2510.00938](https://doi.org/10.48550/arXiv.2510.00938) |

## Submission history

From: ShengYun Peng \[[view email](https://arxiv.org/show-email/38dbe820/2510.00938)\]  
**\[v1\]** Wed, 1 Oct 2025 14:15:43 UTC (3,020 KB)  

[Which authors of this paper are endorsers?](https://arxiv.org/auth/show-endorsers/2510.00938) | Disable MathJax ([What is MathJax?](https://info.arxiv.org/help/mathjax.html))