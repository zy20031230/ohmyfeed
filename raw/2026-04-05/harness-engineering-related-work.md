---
title: "Harness Engineering 相关工作调研"
source_type: web
fetched_at: 2026-04-05T00:15:00+08:00
note: "Meta-Harness 论文引出的 harness/context engineering 相关工作汇总"
---

# Harness Engineering 相关工作

> 来源：arxiv, 项目页面。围绕 Meta-Harness (arXiv:2603.28052) 梳理的 harness 优化领域图谱。

---

## 核心概念：什么是 Harness

**Harness = 模型周围的代码层**——决定存什么、取什么、展示什么给模型。包括 prompt 构造、记忆管理、检索策略、工具调用编排、状态更新逻辑。

**关键数据**：同一模型换 harness 可产生 **6 倍性能差距**（Meta-Harness 论文引用）。

---

## 一、自动搜索/优化 harness 的方法

### 1. Meta-Harness (Stanford/MIT, 2026-03)

- arXiv:2603.28052
- **方法**：Coding agent（Claude Code + Opus 4.6）通过文件系统访问所有历史候选的源码 + 执行轨迹 + 分数，每次迭代读 82 个文件，处理最多 1000 万 token 诊断信息
- **结果**：文本分类 +7.7 分（vs ACE），数学推理 +4.7 分跨 5 模型，TerminalBench-2 #1（Haiku 4.5）
- **核心创新**：full history via filesystem——不压缩反馈，让 agent 自己选择查什么

### 2. AlphaEvolve (Google DeepMind, 2025-06)

- arXiv:2506.13131
- **方法**：进化式 coding agent pipeline，搜索算法代码。用 LLM 作为 mutation 和 crossover 操作符，在 program database 上进化
- **与 Meta-Harness 的区别**：AlphaEvolve 搜索的是特定函数/算法，Meta-Harness 搜索的是完整的上下文管理系统。AlphaEvolve 用 program database + 分数作为反馈（~22K tokens），远小于 Meta-Harness 的 10M
- **关联**：OpenEvolve 是其开源版本，Meta-Harness 在实验中直接超越了 OpenEvolve

### 3. TextGrad (Stanford, 2024-06)

- arXiv:2406.07496
- 作者：Mert Yuksekgonul, Federico Bianchi, Joseph Boen
- **方法**：把 LLM 系统的优化类比为神经网络的反向传播——用"文本梯度"（textual feedback）替代数值梯度，实现 compound AI 系统的自动优化
- **局限**：只看当前输出 + 一个 LLM 生成的 critique，无历史记忆（~15K tokens/iter）
- **地位**：Harness 优化的重要先驱工作，但无法处理长链依赖

### 4. OPRO (Google DeepMind, 2023-09)

- "Large Language Models as Optimizers"
- **方法**：用 LLM 本身作为优化器，输入历史 (prompt, score) 对，输出新 prompt
- **局限**：只有标量分数反馈（~2K tokens/iter），无执行轨迹、无诊断信息
- **地位**：Prompt 优化的经典方法，但远不足以做 harness 优化

### 5. GEPA (2025)

- arXiv:2501.16673
- **方法**：从 rollout 轨迹生成反思反馈（reflective feedback），是目前反馈最丰富的先前方法
- **局限**：所有反馈序列化到单一 prompt，proposer 无法选择性查询（~8K tokens/iter）
- **与 Meta-Harness 的区别**：GEPA 是"看所有但压缩"，Meta-Harness 是"不压缩但选择性看"

### 6. TTT-Discover (2024-10)

- arXiv:2410.18514
- **方法**：用 PUCT 选择候选，通过 RL 权重更新（而非 in-context optimization），上下文部分编码进模型权重
- **与 Meta-Harness 的直接对比**：Meta-Harness 用 4 次评估就达到 TTT-Discover 60 次评估的精度

---

## 二、Context Engineering（上下文工程）

### 7. ACE — Agentic Context Engineering

- Meta-Harness 的主要 baseline
- **方法**：手工设计的上下文管理系统，用于在线文本分类
- **被 Meta-Harness 超越**：+7.7 分，同时 context token 减少 4 倍
- **意义**：定义了"context engineering"这个问题——不只是写 prompt，而是设计完整的上下文管理程序

### 8. Context Engineering for Multi-Agent LLM Code Assistants (2025-08)

- arXiv:2508.08322
- **方法**：组合多个 AI 组件（Intent Translator, Research Phase, Code Generator），通过 context engineering workflow 处理复杂多文件项目
- **与 Harness 的关系**：这是 harness 在多 agent 场景中的手工实现

### 9. View-oriented Conversation Compiler for Agent Trace Analysis (2026-03)

- arXiv:2603.29678
- **方法**：Agent 轨迹结构化分析——现代 agent 对话包含嵌套 tool calls、chain-of-thought、中间结果，需要"编译"成不同视图来分析
- **与 Harness 的关系**：直接关联"context engineering"和"agent trace analysis"——这是理解 harness 效果的基础工具

---

## 三、Agent Workflow 搜索与优化

### 10. ADAS — Automated Design of Agentic Systems (2024)

- **方法**：Meta-agent 编程新 agent，从历史发现中学习
- **搜索空间**：workflow graphs，而非 harness 代码
- **与 Meta-Harness 的区别**：ADAS 搜索 agent 架构（模块组合），Meta-Harness 搜索单个模块内部的上下文管理逻辑

### 11. FunSearch (Google DeepMind, 2023-12)

- arXiv:2312.17581
- **方法**：用 LLM 搜索数学函数，发现了新的 cap set 下界
- **与 Harness 的关系**：FunSearch 是在"函数空间"搜索，Meta-Harness 将这个思想扩展到"harness 空间"

### 12. SKILL0: In-Context Agentic RL for Skill Internalization (2026-04)

- arXiv:2604.02268
- **方法**：Agent skills（运行时动态加载的程序知识包）的内化——通过 in-context RL 把外部 skill 编码进模型行为
- **与 Harness 的关系**：Skills 是 harness 的组成部分。SKILL0 研究的是"什么时候 skill 应该从 harness（外部加载）变成模型内部知识"

---

## 四、技术图谱总结

```
Harness Engineering 技术图谱

优化目标：
├── Prompt 优化 (OPRO, TextGrad) ← 最窄
├── Program/Function 搜索 (FunSearch, AlphaEvolve) ← 搜索代码片段
├── Context Management 优化 (ACE, Meta-Harness) ← 搜索完整上下文系统
└── Agent Architecture 搜索 (ADAS) ← 最宽，搜索整个 agent 设计

反馈丰富度（tokens/iter）：
OPRO(2K) → TextGrad(15K) → AlphaEvolve(22K) → GEPA(30K) → Meta-Harness(10M)
                                                             ↑ 3个数量级跳跃

关键演进：
2023: OPRO — LLM as optimizer（标量反馈）
2024: TextGrad — 文本梯度（文本反馈）
2024: FunSearch/AlphaEvolve — 进化式代码搜索（program 反馈）
2025: ACE — 定义 context engineering 问题
2026: Meta-Harness — full history via filesystem（执行轨迹反馈）
      ↑ 关键突破：从"压缩后喂给 LLM" 到 "让 coding agent 自己在文件系统中查"
```

## 五、开放问题

1. **多 agent 场景**：Meta-Harness 优化单个 harness，但真实系统往往是多 agent 协作。如何搜索多个 harness 的协同配置？
2. **持续适应**：当前方法都是离线搜索。能否让 harness 在部署中持续自我优化？
3. **安全约束下的优化**：Meta-Harness 纯粹优化性能。如果加入安全约束（不能泄露数据、不能执行危险操作），搜索空间和方法需要如何变化？
4. **Harness 的可解释性**：发现的 harness 是"为什么有效"的？还是仅仅是经验上好用？
5. **与 Agent Safety 的交叉**：Harness 本质上是 agent 的"外骨骼"——它同时决定了能力和约束。Harness engineering 和 agentic safety 的交叉点在哪里？
