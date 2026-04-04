---
title: "Summary: Meta-Harness — End-to-End Optimization of Model Harnesses"
url: "https://arxiv.org/abs/2603.28052"
source_type: clipped
fetched_at: 2026-04-04T23:00:00+08:00
note: "User-requested deep summary of Stanford/MIT paper on automated harness engineering"
compiled: true
compiled_to: "[[meta-harness-automated-harness-engineering]]"
---

# Meta-Harness: End-to-End Optimization of Model Harnesses

**作者**：Yoonho Lee, Roshen Nair, Qizheng Zhang (Stanford), Kangwook Lee (KRAFTON), Omar Khattab (MIT), Chelsea Finn (Stanford)
**日期**：2026-03-30 | **分类**：cs.AI
**项目页**：https://yoonholee.com/meta-harness/
**代码**：https://github.com/stanford-iris-lab/meta-harness-tbench2-artifact

## TL;DR

LLM 系统的性能不只取决于模型权重，还取决于**harness**——决定"存什么、取什么、展示什么给模型"的那层代码。改变 harness 可以在同一 benchmark 上造成 **6 倍性能差距**。Meta-Harness 是一个用 coding agent 自动搜索最优 harness 代码的系统：让 agent 通过文件系统访问所有历史候选的源码、分数和执行轨迹，提出改进。在三个任务上超越手工设计和现有优化器。

## 核心概念：什么是 Harness？

**Harness = 模型周围的代码层**，具体包括：
- **存储**什么信息到记忆/状态中
- **检索**什么信息作为上下文
- **展示**什么信息给模型（prompt 构造）
- **工具调用**和**编排逻辑**

这不是 prompt engineering——它是整个**上下文管理系统的程序化描述**。一个 harness 是一个有状态的程序，包裹着 LLM，决定模型在每一步看到什么。

**关键洞察**：harness 的重要性经常被低估。论文引用数据显示，**同一个模型，换 harness 可以有 6 倍性能差距**。但 harness 工程至今基本靠手工：看 failure → 调 heuristics → 反复试。

## Meta-Harness 的工作原理

### 搜索循环

```
1. Agent 读取文件系统（包含所有历史候选的源码 + 分数 + 执行轨迹）
2. Agent 提出新 harness（一个 Python 文件）
3. 评估新 harness 在目标任务上的表现
4. 将结果（代码 + 轨迹 + 分数）存入文件系统的新目录
5. 重复
```

### 与现有方法的关键区别

| 方法 | 历史访问 | 反馈内容 | 每次迭代 token |
|------|---------|---------|--------------|
| OPRO | 窗口 | (解, 分数) 对 | ~2K |
| TextGrad | 上一次 | 文本反馈 | ~15K |
| AlphaEvolve | 窗口 | 程序库 + 分数 | ~22K |
| **Meta-Harness** | **全部** | **所有日志和分数** | **~10M** |

差距是**三个数量级**。Meta-Harness 不压缩反馈，而是让 agent 通过 `grep`/`cat` 自己选择看什么——因为有用的诊断信息远超 context window。

### 为什么用 Coding Agent 而非 Raw LLM

- 单次评估可产生最多 **1000 万 token** 的诊断信息
- 远超任何模型的 context window
- Agent 必须自己决定**检查什么**（而不是把所有信息塞进 prompt）
- 实践中，proposer 每次迭代平均读 **82 个文件**，引用 **20+ 个历史候选**
- 用标准文件操作（grep, cat）而非单一 prompt 检索

### 实现细节

- Proposer：Claude Code + Opus 4.6
- 每个 harness 是单文件 Python 程序
- 通过 Claude Code skill 指导 agent：在哪写新 harness、怎么查看历史、哪些文件不能改
- 典型运行：约 20 次迭代，评估 ~60 个 harness

## 实验结果

### 实验 1：在线文本分类

- **超越 ACE（Agentic Context Engineering）7.7 分**
- 同时使用 **4 倍少的 context token**
- 用 4 次评估就追上了 TTT-Discover 需要 60 次评估才达到的精度

### 实验 2：检索增强数学推理

- 200 道 IMO 级别数学题
- 单个发现的 harness 在 **5 个 held-out 模型**上平均提升 **4.7 分**
- 跨模型泛化：一个 harness 对多个不同模型都有效

### 实验 3：Agentic Coding（TerminalBench-2）

- 发现的 harness **超越 Terminus-KIRA**
- 在所有 Claude Haiku 4.5 agent 中排名 **#1**
- 这说明 harness 优化在 agent 编程场景中同样有效

## Proposer 的行为分析（Appendix A）

论文分析了 proposer 的实际行为模式：

1. **广泛阅读**：跨 20+ 历史候选阅读代码和日志
2. **因果推理**：不只看"哪个分高"，而是分析"为什么失败"
   - 例：识别出 confounded edits（多个变更混在一起导致无法归因）
   - 然后采用更安全的单变量修改策略
3. **从回归中学习**：经历多次回归后，proposer 转向更保守的修改方式
4. **选择性检查**：不是看所有文件，而是根据当前假设选择相关的历史候选来检查

## 为什么这篇论文重要

### 1. Harness > Prompt

论文提出的框架把"提示工程"提升到了"harness 工程"——不只是优化给模型看的文字，而是优化**整个上下文管理的程序逻辑**。这包括记忆管理、检索策略、状态更新、工具调用编排。

### 2. 文件系统是 Agent 的自然接口

Meta-Harness 的核心设计选择是**把所有历史暴露为文件系统**，让 agent 用 grep/cat 自己查。这与 Mintlify 的 VFS 思想、Karpathy 的 LLM Knowledge Base 模式一脉相承：文件系统 + CLI 是 agent 与知识交互的最自然接口。

### 3. Agent 自我改进的实际案例

这是一个 agent（Claude Code）改进另一个 agent 的"外壳"的系统。它展示了 agent 能进行**因果推理**而不只是模式匹配——通过分析执行轨迹追溯失败原因。这对 agent 的自我改进和调试能力有启示。

### 4. 跨模型泛化

数学推理实验中，一个针对特定模型优化的 harness 在 5 个不同模型上都提升了表现。这暗示好的 harness 设计捕获的是**任务的结构性需求**，而不是特定模型的 quirks。

## 与 ohmyfeed 的关联

- ohmyfeed 的 `/kb` skill 本质上就是一个 harness——决定 Claude Code 看到什么 kb 文件、怎么检索、怎么写入
- Meta-Harness 的 "full history via filesystem" 思想与 kb 的三层索引 + grep 设计高度一致
- 启示：ohmyfeed 的 skill 本身可以成为 Meta-Harness 优化的对象——自动搜索更好的 compile/search/report 策略

## 局限性

- Proposer 使用 Opus 4.6，成本很高
- 搜索效率依赖 coding agent 能力，2026 年初之前不实用（论文自述）
- 三个实验领域相对简单，更复杂的 agent 系统（如多 agent 协作）未测试
- 没有与 agent-based optimization 的其他方法（如 ADAS）做直接对比

## 相关工作

- **AlphaEvolve/OpenEvolve**：搜索程序空间，但用压缩反馈
- **GEPA**：从 rollout 轨迹生成反思反馈，但压缩为摘要
- **ACE (Agentic Context Engineering)**：手工设计的上下文管理，被 Meta-Harness 超越
- **Memory/retrieval-augmented LMs**：自适应访问外部知识的思想来源
