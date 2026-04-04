---
title: "Meta-Harness: End-to-End Optimization of Model Harnesses"
date: 2026-03-30
kind: paper
source: arxiv
url: "https://arxiv.org/abs/2603.28052"
primary_topic: agents
topics: ["[[agents]]", "[[llm]]"]
tags: [harness,context-engineering,agent-optimization,filesystem,coding-agent,stanford,mit]
raw: "[[raw/2026-04-04/summary-meta-harness]]"
---

Stanford + MIT + KRAFTON。LLM 系统性能不只取决于模型权重，还取决于 **harness**——决定"存什么、取什么、展示什么给模型"的代码层。换 harness 可造成 **6 倍性能差距**。Meta-Harness 让 coding agent 通过文件系统自动搜索最优 harness 代码。

## 核心概念

**Harness ≠ Prompt**。Harness 是一个有状态的程序，包括：记忆管理、检索策略、prompt 构造、工具调用编排、状态更新逻辑。它是整个上下文管理系统的程序化描述。

## 方法

- Proposer（Claude Code + Opus 4.6）通过**文件系统**访问所有历史候选的源码 + 执行轨迹 + 分数
- 用 `grep`/`cat` 选择性检查，而非把所有信息塞进 prompt
- 每次迭代读 **82 个文件**，引用 20+ 历史候选
- 单次评估产生最多 **1000 万 token** 诊断信息（比现有方法高 3 个数量级）
- Agent 展现**因果推理**：分析执行轨迹追溯失败原因，识别 confounded edits，转向单变量修改

## 结果

| 任务 | 对比 | 提升 |
|------|------|------|
| 文本分类 | vs ACE（手工上下文管理）| +7.7 分，token 减少 4x |
| 数学推理 | 200 道 IMO 题，5 个 held-out 模型 | 平均 +4.7 分（跨模型泛化）|
| Agentic coding | TerminalBench-2 | 所有 Haiku 4.5 agent 中 #1 |

## 关键洞察

1. **Harness 的重要性被严重低估**——换代码比换模型影响更大
2. **文件系统是 agent 与历史经验交互的自然接口**——与 Mintlify VFS、Karpathy LLM KB 一脉相承
3. **跨模型泛化**——好的 harness 捕获任务结构需求，不是特定模型 quirks
4. **Agent 自我改进可行**——coding agent 能对另一个 agent 的外壳做因果推理和优化

## Related

- [[mintlify-vfs-rag|Mintlify VFS]] — 文件系统作为 agent 接口的工业实践
- [[proceedrl-process-critic|ProCeedRL]] — Agent 推理增强的另一路径
- [[memory-forgetting-agents|Memory Forgetting]] — 记忆管理是 harness 的组成部分
