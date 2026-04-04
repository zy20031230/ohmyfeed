---
title: "Agentic Safety 近 90 天论文：工具调用安全与轨迹级评测"
date: 2026-03-11
kind: article
source: research-notes
url: ""
primary_topic: agentic-safety
topics: ["[[agentic-safety]]", "[[ai-safety]]", "[[agents]]"]
tags: [agentic-safety,recent,tool-call-safety,multi-turn,guardrails,trajectory]
raw: "[[raw/safety_agent/agentic_safety_recent_90_days]]"
---

2025-12 到 2026-03 的 Agentic Safety 最新论文深度分析，聚焦四大趋势。

## 四大趋势

1. **安全评测从"文本输出"转向"工具调用和行动轨迹"**
2. **从单轮问答扩展到多轮交互、长时程执行**
3. **Guardrail 开始进入 agent 的推理和执行过程**
4. **形式化方法和可信执行环境提供更强保证**

## 代表性论文

- **Mind the GAP** (arXiv:2602.16943) — 文本安全不迁移到工具调用安全。核心贡献：把评测单位从"回复内容"推进到"行为执行"
- **Unsafer in Many Turns** — 多轮交互中的安全退化
- 更多论文详见 raw 原文

## 核心洞察

仅靠文本层面安全评测不足以判断 agent 是否真的安全。System prompt 的措辞对工具调用安全有显著影响。

## Related

- [[agentic-safety-milestones-2023-2026|里程碑工作]]
- [[agentic-safety-field-map|领域脉络图]]
- [[atbench-long-horizon-safety|ATBench]] — kb 中已有的 Agent 长期安全 benchmark
