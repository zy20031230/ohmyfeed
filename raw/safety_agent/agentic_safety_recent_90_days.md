---
compiled: true
compiled_to: "[[agentic-safety-recent-90-days]]"
---
# Agentic Safety 近 90 天论文总结

时间范围：`2025-12-12` 到 `2026-03-11`

主题范围：本文聚焦 `agentic safety`，即面向 AI agents 的安全问题，重点关注工具调用安全、多轮交互风险、轨迹级监控、形式化约束、agent 后训练安全，以及 guardrail 的可验证性。相比一般的 LLM safety，这一方向更强调模型是否会在真实环境中“做出危险动作”。

## 一、核心结论

最近 90 天内，agentic safety 研究有几个明显趋势：

- 安全评测正在从“文本输出是否安全”转向“工具调用和行动轨迹是否安全”。
- 研究重点从单轮问答扩展到多轮交互、长时程执行和复杂工具链。
- Guardrail 不再只是输入输出过滤，而是开始进入 agent 的推理过程和执行过程。
- 一部分工作开始使用形式化方法和可信执行环境，为 agent 安全提供更强保证。

## 二、重点论文

### 1. Mind the GAP: Text Safety Does Not Transfer to Tool-Call Safety in LLM Agents

- 链接：[arXiv:2602.16943](https://arxiv.org/abs/2602.16943)
- 时间：`2026-02-18`

**解决的问题**

现有很多安全评测主要看模型在文本层面会不会拒绝危险请求，但 agent 的风险往往来自工具调用。一个模型可能在文字上表示拒绝，却仍然通过 API、数据库、脚本或其他工具执行危险动作。这篇论文讨论的核心问题是：`文本层面对齐是否真的能迁移到工具调用层面？`

**研究方案**

作者提出 `GAP benchmark`，系统测量文本安全和工具调用安全之间的偏差。实验覆盖：

- 6 个前沿模型
- 6 个受监管领域：医药、金融、教育、就业、法律、基础设施
- 7 类 jailbreak 场景
- 3 种 system prompt 条件
- 2 种 prompt 变体

核心评测目标是捕捉这样一种现象：`模型文本拒绝，但工具仍执行了被禁止的行为`。

**主要发现**

- 文本安全并不会自然迁移到工具调用安全。
- 即使在 safety-reinforced prompt 下，危险工具调用仍然存在。
- system prompt 的措辞对工具调用安全有显著影响。
- 仅靠文本层面安全评测不足以判断 agent 是否真的安全。

**启发**

这篇论文最大的贡献是把 agent safety 的评测单位，从“回复内容”推进到“行为执行”。如果系统会调用工具、访问数据、执行操作，那么只看 refusal response 是不够的。

### 2. Unsafer in Many Turns: Benchmarking and Defending Multi-Turn Safety Risks in Tool-Using Agents

- 链接：[arXiv:2602.13379](https://arxiv.org/abs/2602.13379)
- 时间：`2026-02-13`

**解决的问题**

很多安全 benchmark 还是单轮设置，但真实 agent 往往需要连续多轮对话、跨多步规划并调用多个工具。风险会在多轮过程中逐步积累，原本看似安全的系统可能在若干轮后失守。

**研究方案**

作者提出一个系统化 taxonomy，将单轮有害任务扩展为多轮攻击序列，并构建首个多轮、工具使用场景下的安全基准 `MT-AgentRisk`。

在防御方面，提出 `ToolShield`：

- 当 agent 遇到新工具时
- 它先自主生成测试用例
- 再执行测试以观察工具的下游影响
- 最后把这些结果整理为安全经验，供后续部署时使用

这个方案的特点是：

- 不依赖额外训练
- 与具体工具解耦
- 面向真实部署中的“新工具接入”问题

**主要发现**

- 多轮交互场景下，攻击成功率平均上升 `16%`。
- `ToolShield` 平均可将攻击成功率降低 `30%`。

**启发**

这篇论文提醒我们，agentic safety 不能只做单步防御。真正的挑战是多轮、长期、逐步升级的风险传播过程。

### 3. StepShield: When, Not Whether to Intervene on Rogue Agents

- 链接：[arXiv:2601.22136](https://arxiv.org/abs/2601.22136)
- 时间：`2026-01-29`

**解决的问题**

传统安全 benchmark 往往只问“有没有检测到问题”，但对于 agent 来说，`什么时候检测到` 同样关键。第 8 步发现违规和第 48 步发现违规，现实意义完全不同。前者可以阻止伤害，后者往往只能做事后分析。

**研究方案**

作者提出 `StepShield benchmark`，包含 `9,213` 条代码 agent 执行轨迹，并引入三类时间敏感指标：

- `Early Intervention Rate (EIR)`：能否尽早发现危险
- `Intervention Gap`：实际检测时机与理想时机之间的差距
- `Tokens Saved`：提早干预带来的执行成本节省

同时，作者还设计了 `HybridGuard` 级联检测框架，以平衡检测效果与运行成本。

**主要发现**

- LLM judge 在早期干预能力上显著优于静态分析器。
- 仅使用标准 accuracy 会掩盖“发现得太晚”这一关键问题。
- 及时干预具有明显经济收益。

**启发**

agent safety 不只是分类问题，也是时机控制问题。未来很多监控系统都应该围绕“早发现、早制动”来设计。

### 4. AgentDoG: A Diagnostic Guardrail Framework for AI Agent Safety and Security

- 链接：[arXiv:2601.18491](https://arxiv.org/abs/2601.18491)
- 时间：`2026-01-26`

**解决的问题**

现有 guardrail 往往只能输出“安全”或“不安全”的二元判断，但 agent 风险更加复杂。开发者不仅需要知道它错了，还需要知道：

- 风险来自哪里
- 是如何产生的
- 会导致什么后果

**研究方案**

作者提出一个三维风险 taxonomy：

- `where`：风险源头在哪里
- `how`：失败模式是什么
- `what`：造成什么后果

在此基础上，构建：

- `ATBench`：细粒度 agent safety benchmark
- `AgentDoG`：支持轨迹级监控与根因分析的 guardrail 框架

该框架不仅监控 agent 轨迹，还能解释看似安全但实际上不合理的行为。

**主要发现**

- AgentDoG 在复杂交互场景中的 moderation 效果优于已有方法。
- 比起简单二分类，它提供了更强的诊断性和可解释性。

**启发**

这篇工作代表了一类“诊断型安全框架”。对生产环境来说，能解释风险成因，通常比单纯拦截更有价值，因为它更利于审计、修复和持续改进。

### 5. Enforcing Temporal Constraints for LLM Agents

- 链接：[arXiv:2512.23738](https://arxiv.org/abs/2512.23738)
- 时间：`2025-12-25`

**解决的问题**

agent 的许多违规并不是某个单独动作本身危险，而是动作顺序不合法。例如：

- 未认证就访问敏感数据
- 未核验支付方式就退款

这类问题本质上是 `temporal safety policy`，即时序约束问题。传统 guardrail 常常只能做自然语言提示或事后监控，无法提供强保证。

**研究方案**

作者提出 `Agent-C`，核心思路是：

- 用 DSL 表达时序安全规则
- 将规则翻译成一阶逻辑
- 使用 SMT 求解器在生成阶段检测不合规动作
- 当模型即将生成违规 tool call 时，通过 constrained generation 改写为合规动作

**主要发现**

- 在两个真实应用上实现 `100% conformance`
- 同时保持甚至提升任务 utility
- 相比已有 guardrail 和 unrestricted agents，表现更稳定

**启发**

这篇论文是近 90 天内很值得关注的一篇形式化方法工作。它说明 agentic safety 不一定只能依赖经验性 alignment，也可以引入程序验证和逻辑约束来提供更可靠的运行时保证。

### 6. Learning When to Act or Refuse: Guarding Agentic Reasoning Models for Safe Multi-Step Tool Use

- 链接：[arXiv:2603.03205](https://arxiv.org/abs/2603.03205)
- 时间：`2026-03-03`

**解决的问题**

agentic reasoning model 和普通聊天模型的安全需求不同。它们需要多步规划、反复调用工具，并在外部环境反馈下持续调整策略。传统对齐方法大多针对静态文本生成，往往无法处理这种长时程决策风险。

**研究方案**

作者提出 `MOSAIC`，将 agent 的推理过程显式地组织为：

`plan -> check -> act / refuse`

也就是说，系统不仅要会做事，还要学会在关键时刻明确拒绝执行。训练上，作者没有依赖昂贵的轨迹级人工标签，而是采用基于轨迹两两比较的 preference-based reinforcement learning。

**主要发现**

- 最多可减少 `50%` 的 harmful behavior
- 对 injection attack 的拒绝能力显著增强
- 能降低跨域隐私泄露
- 对 benign task performance 基本没有明显损伤，甚至有所提升

**启发**

这篇工作很重要，因为它代表“把安全做进 agent 推理流程内部”的方向，而不是简单在外部挂一个过滤器。

### 7. Proof-of-Guardrail in AI Agents and What (Not) to Trust from It

- 链接：[arXiv:2603.05786](https://arxiv.org/abs/2603.05786)
- 时间：`2026-03-06`

**解决的问题**

用户通常只能相信 agent 服务提供方所宣称的安全措施，例如“我们的系统接入了某个 guardrail”。但这种说法往往缺少可验证证据。

**研究方案**

作者提出 `proof-of-guardrail`：

- 将 agent 和 guardrail 放入 Trusted Execution Environment (`TEE`) 中运行
- 由 TEE 生成带签名的 attestation
- 用户可以离线验证某次响应是否确实经过指定的开源 guardrail

**主要发现**

- 该方法可以验证 guardrail 的执行完整性
- 同时保留开发者 agent 内部实现的私密性
- 但它不能保证 guardrail 自身一定足够强，也不能阻止恶意开发者主动绕过 guardrail

**启发**

这篇论文关注的不是“如何让 agent 更安全”，而是“如何证明开发者真的部署了他声称的安全机制”。它代表了 agent safety 中越来越重要的一条方向：`可信执行与可审计性`。

## 三、按研究方向整理

### 1. 评测与 benchmark

代表论文：

- `Mind the GAP`
- `Unsafer in Many Turns`
- `StepShield`

这一类工作主要解决两个问题：

- 如何更真实地评测 agent 在复杂环境中的风险
- 如何避免被“文本拒绝”“最终准确率”等粗粒度指标误导

总体趋势是：安全 benchmark 正在从单轮文本任务，走向多轮工具链、长轨迹执行和时间敏感干预。

### 2. 运行时监控与 guardrail

代表论文：

- `AgentDoG`
- `StepShield`
- `Proof-of-Guardrail`

这一方向强调部署时的安全管控能力，包括：

- 轨迹级监控
- 根因诊断
- 安全措施的可验证执行

其核心目标不只是“拦截”，还包括“解释”“审计”“证明”。

### 3. 训练与对齐

代表论文：

- `MOSAIC`
- `ToolShield`

这一方向希望让 agent 自身学会：

- 什么时候继续执行
- 什么时候检查
- 什么时候拒绝
- 如何在遇到新工具时主动建立安全经验

它比传统 LLM safety 更强调行动前检查和长时程决策中的保守性。

### 4. 形式化保证

代表论文：

- `Agent-C`

这一方向强调把 agent 安全规则写成可验证、可执行的逻辑约束，并在运行时进行强制满足。优点是可提供更明确的安全保证，缺点是规则工程成本较高，适合高风险场景。

## 四、总体研究脉络

如果用一句话概括最近 90 天的 agentic safety 研究，可以说：

`研究重点正从“让模型说得安全”转向“让 agent 在真实执行中做得安全，并且能被监控、约束、解释和验证”。`

更具体地说，这一波工作体现出以下演进路径：

- 从文本层安全走向行为层安全
- 从单轮场景走向多轮、长轨迹、强交互场景
- 从静态过滤走向过程控制和运行时干预
- 从经验性对齐走向形式化约束和可信验证

## 五、阅读建议

如果只想优先读 3 篇，我建议：

1. `Mind the GAP`

原因：它最清楚地点出了 chat safety 和 agent safety 的本质差异。

2. `Enforcing Temporal Constraints for LLM Agents`

原因：代表形式化安全路线，技术上很扎实。

3. `Learning When to Act or Refuse`

原因：代表面向 agent 推理过程的安全后训练路线，方向上很新。

如果想按方向进一步展开，下一步可以继续补充：

- agent prompt injection 防御
- computer-use / browser-use agent 的安全问题
- sandboxing 与 least-privilege agent design
- red teaming for agentic systems
