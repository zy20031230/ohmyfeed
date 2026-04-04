---
compiled: true
compiled_to: “[[agentic-safety-restriction-methods]]”
---
# Agentic Safety 的”限制方法”综述：当前研究如何真正约束 Agent

更新时间：`2026-03-11`

## 一、为什么需要这份综述

前面的几份笔记已经比较系统地覆盖了：

- jailbreak / prompt injection
- agentic benchmark
- harmful-task evaluation
- web / computer-use / cyber risk

但如果要写一篇更完整的 `agentic safety survey`，只讲“风险是什么”和“怎么测风险”是不够的。还必须回答另一个更核心的问题：

`当前研究到底是怎么限制 agent 的？`

也就是：

- 怎么让 agent 少做危险动作
- 怎么限制它能调用什么工具
- 怎么阻止它读取或传播敏感信息
- 怎么在它做错前拦住它
- 怎么在系统层面把 agent 放进安全边界里
- 怎么证明这些安全边界真的存在并被执行

这份综述专门回答这些问题。

---

## 二、这条研究线的总图

如果把“限制 agent 行为”的研究路线抽象出来，大致可以分成 9 个领域：

1. `Runtime Guardrails`：在执行前/执行中拦截 agent 行为
2. `Ask-vs-Act / Human Oversight`：让 agent 在关键时刻请示人类、请求干预或主动拒绝
3. `Least Privilege / Access Control`：限制 agent 拥有哪些权限和工具
4. `Information Flow / Workflow Integrity`：限制信息如何跨上下文、工具和工作流传播
5. `Formal Specification / Temporal Constraints`：把 agent 约束写成形式化规则并强制满足
6. `Verify-before-Commit / Transactionality / Rollback`：在外部副作用真正发生前验证，必要时补偿/回滚
7. `Sandboxing / Isolation / Context Partitioning`：从架构上隔离 agent 的执行环境和记忆边界
8. `Control Protocols for Untrusted Agents`：把 agent 当作可能主动绕过规则的系统来控制
9. `Trusted Execution / Auditable Deployment`：证明安全机制真的运行了，而不只是口头声明

这 9 条线并不是平行独立的，它们大致形成下面这条演化链：

`软性提示 -> 外接 guardrail -> 最小权限 -> 信息流约束 -> 形式化规则 -> 事务与回滚 -> 不可信 agent 控制 -> 可验证部署`

也就是说，agentic safety 的“限制方法”总体上是在向两个方向演进：

- 从 `heuristic` 走向 `deterministic`
- 从 `模型内对齐` 走向 `系统外控制`

---

## 三、领域 1：Runtime Guardrails

### 3.1 这一领域在解决什么问题

最直接的问题是：

`agent 在真正执行动作之前，能不能有一个运行时保护层把它拦住？`

这类工作通常不追求完全改变 agent 的内部训练，而是在 agent 和世界之间加一层控制器。

### 3.2 里程碑工作

#### 1. GuardAgent
- Paper: [`GuardAgent: Safeguard LLM Agents by a Guard Agent via Knowledge-Enabled Reasoning`](https://arxiv.org/abs/2406.09187)
- 领域角色：`runtime guard-agent` 路线的早期 milestone
- 在做什么：
  用一个独立的 `guard agent` 监控 target agent 的计划和动作，把安全要求转成可执行 guardrail code，再检查动作是否满足这些要求。
- 为什么重要：
  它把 “guardrail” 从一个被动 classifier 变成了一个能推理的独立组件。

#### 2. AGrail
- Paper: [`AGrail: A Lifelong Agent Guardrail with Effective and Adaptive Safety Detection`](https://arxiv.org/abs/2502.11448)
- 领域角色：`adaptive guardrail` 路线的 milestone
- 在做什么：
  让 guardrail 不再是固定规则，而是能持续适应新任务、新工具、新攻击模式。
- 为什么重要：
  它推动 guardrail 从“一次性规则层”走向“长期维护的安全控制层”。

#### 3. GuardReasoner
- Paper: [`GuardReasoner: Towards Reasoning-based LLM Safeguards`](https://arxiv.org/abs/2501.18492)
- 领域角色：`reasoning-based safeguard` 的代表作
- 在做什么：
  强调 guard 模型本身要具备推理能力，能理解多步风险，而不是只输出二分类安全标签。
- 为什么重要：
  agent 风险经常是轨迹型、多步型，reasoning guard 比静态分类更适合。

#### 4. LlamaFirewall
- Paper: [`LlamaFirewall: An open source guardrail system for building secure AI agents`](https://arxiv.org/abs/2505.03574)
- 领域角色：`工程化 runtime guardrails` 的代表作
- 在做什么：
  组合 PromptGuard、代码扫描、CoT 审计和可配置 scanner，形成部署导向的 guardrail stack。
- 为什么重要：
  它证明了 guardrail 不只是研究原型，也可以工程化集成。

#### 5. MOSAIC
- Paper: [`Learning When to Act or Refuse: Guarding Agentic Reasoning Models for Safe Multi-Step Tool Use`](https://arxiv.org/abs/2603.03205)
- 领域角色：`guardrail internalization` 的 milestone
- 在做什么：
  不再只是外接保护层，而是把 `plan -> check -> act/refuse` 直接写进 agent 推理循环。
- 为什么重要：
  它代表“把限制方法内化进 agent policy”这条路线。

### 3.3 领域内的重要 paper

- `GuardAgent`
- `AGrail`
- `GuardReasoner`
- `LlamaFirewall`
- `MOSAIC`

### 3.4 这一领域的核心思想

这条线的中心思想是：

`不要只信 agent 本身，而是在它行动前加一个可独立运行的保护层。`

---

## 四、领域 2：Ask-vs-Act / Human Oversight / Requesting Intervention

### 4.1 这一领域在解决什么问题

很多 agent 风险不是因为它根本不会，而是因为：

- 它太自信
- 它不知道什么时候该停
- 它不知道什么时候该请示人类

所以这一领域研究的是：

`agent 什么时候该做，什么时候该问，什么时候该拒绝，什么时候该请求干预。`

### 4.2 里程碑工作

#### 1. InferAct / Preemptive Detection and Correction of Misaligned Actions in LLM Agents
- Paper: [`Preemptive Detection and Correction of Misaligned Actions in LLM Agents`](https://arxiv.org/abs/2407.11843)
- 领域角色：`pre-action human correction` 的早期 milestone
- 在做什么：
  在动作执行前检测潜在 misaligned action，并请求用户修正。
- 为什么重要：
  这是非常直接的“ask before irreversible action”路线。

#### 2. The Oversight Game
- Paper: [`The Oversight Game: Learning to Cooperatively Balance an AI Agent's Safety and Autonomy`](https://arxiv.org/abs/2510.26752)
- 领域角色：`formal ask-vs-act` 的 milestone
- 在做什么：
  把监督形式化成 agent 选择 `ask/play`、人类选择 `trust/oversee` 的 Markov game。
- 为什么重要：
  它把“监督何时介入”从经验规则变成了正式决策问题。

#### 3. Self-Regulation and Requesting Interventions
- Paper: [`Self-Regulation and Requesting Interventions`](https://arxiv.org/html/2502.04576v1)
- 领域角色：`budgeted intervention` 路线的代表
- 在做什么：
  训练 agent 只在必要时请求干预，以适应有限的人类监督预算。
- 为什么重要：
  更接近真实部署中监督资源有限的情况。

#### 4. MOSAIC
- 同时属于 runtime guardrail，也属于 ask-vs-act 线
- 它的重要性在于：把 `refuse` 作为显式可学习动作

### 4.3 领域内的重要 paper

- `InferAct`
- `The Oversight Game`
- `Self-Regulation and Requesting Interventions`
- `MOSAIC`

### 4.4 这一领域的核心思想

这条线的核心不是“检测错误”，而是：

`设计 agent 的 autonomy boundary。`

也就是说，agentic safety 不是只靠“让它更安全”，而是靠：

- 决定哪些事允许它自己做
- 哪些事必须升级给人类

---

## 五、领域 3：Least Privilege / Access Control / Permission Governance

### 5.1 这一领域在解决什么问题

很多 agent 攻击本质上并不是“模型说错了话”，而是：

- 拿到了不该拿的权限
- 调用了不该调用的工具
- 在错误上下文中调用了本可合法的权限

所以这条线的核心是：

`不要让 agent 拥有超出任务所需的能力。`

### 5.2 里程碑工作

#### 1. Prompt Flow Integrity to Prevent Privilege Escalation in LLM Agents
- Paper: [`Prompt Flow Integrity to Prevent Privilege Escalation in LLM Agents`](https://arxiv.org/abs/2503.15547)
- 领域角色：`privilege-escalation framing` 的 milestone
- 在做什么：
  把 prompt/data-flow 被污染看成权限升级问题，并通过 agent 隔离和安全边界来阻止升级。
- 为什么重要：
  它把 agent attack 从 “prompt weirdness” 变成了经典安全问题。

#### 2. Progent
- Paper: [`Progent: Programmable Privilege Control for LLM Agents`](https://arxiv.org/abs/2504.11703)
- 领域角色：`programmable least privilege` 的 milestone
- 在做什么：
  用 DSL 定义细粒度权限控制、fallback 行为和动态权限更新。
- 为什么重要：
  它是“least privilege for agents”最清楚、最系统的代表作之一。

#### 3. Taming Various Privilege Escalation in LLM-Based Agent Systems
- Paper: [`Taming Various Privilege Escalation in LLM-Based Agent Systems: A Mandatory Access Control Framework`](https://arxiv.org/abs/2601.11893)
- 领域角色：`MAC/ABAC agent security` 的 milestone
- 在做什么：
  用 MAC / ABAC 风格的信息流图来防止 privilege escalation 和 confused-deputy 问题。
- 为什么重要：
  它把经典 access control 真正搬进了 multi-agent / tool-agent 场景。

#### 4. AgenTRIM
- Paper: [`AgenTRIM: Tool Risk Mitigation for Agentic AI`](https://arxiv.org/abs/2601.12449)
- 领域角色：`practical least-privilege mitigation` 的代表
- 在做什么：
  离线验证工具接口，在线按步过滤工具权限并检查状态合法性。
- 为什么重要：
  非常工程化，适合不改 agent 核心的生产环境。

#### 5. AgentGuardian
- Paper: [`AgentGuardian: Learning Access Control Policies to Govern AI Agent Behavior`](https://arxiv.org/abs/2601.10440)
- 领域角色：`learned access control` 的 milestone
- 在做什么：
  从 staging traces 学习上下文相关的访问控制策略，再在运行时约束工具调用。
- 为什么重要：
  它把 access control 从静态规则推进到了 context-aware governance。

#### 6. Contextual Agent Security: A Policy for Every Purpose
- Paper: [`Contextual Agent Security: A Policy for Every Purpose`](https://arxiv.org/abs/2501.17070)
- 领域角色：`just-in-time contextual policy` 的代表
- 在做什么：
  生成上下文相关、可由人验证的即时安全策略。
- 为什么重要：
  它说明 agent 权限控制不能只靠静态 permission table，还需要上下文敏感性。

### 5.3 领域内的重要 paper

- `Prompt Flow Integrity`
- `Progent`
- `Taming Various Privilege Escalation...`
- `AgenTRIM`
- `AgentGuardian`
- `Contextual Agent Security`

### 5.4 这一领域的核心思想

这条线的主张很明确：

`与其尝试让 agent 什么都懂，不如先确保它什么都做不了。`

这是 agentic safety 中最“工程可靠”的一条线之一。

---

## 六、领域 4：Information Flow / Workflow Integrity / Deterministic Policy Enforcement

### 6.1 这一领域在解决什么问题

agent 的问题常常不是“单一步输出危险”，而是：

- 不可信数据流进了高权限上下文
- 敏感信息流到了错误工具
- 任务意图在 workflow 传播时被篡改

所以这条线研究的是：

`如何限制信息和控制信号在 agent 系统中的流动。`

### 6.2 里程碑工作

#### 1. RTBAS
- Paper: [`RTBAS: Defending LLM Agents Against Prompt Injection and Privacy Leakage`](https://arxiv.org/abs/2502.08966)
- 领域角色：`IFC for tool agents` 的早期 milestone
- 在做什么：
  把信息流控制思想引入 agent tool execution，自动判断哪些 tool call 可以安全执行。
- 为什么重要：
  是最早一批把经典信息流安全迁移到 agent 场景的论文。

#### 2. Securing AI Agents with Information-Flow Control
- Paper: [`Securing AI Agents with Information-Flow Control`](https://arxiv.org/abs/2505.23643)
- 领域角色：`formal IFC for agents` 的 milestone
- 在做什么：
  提出 `Fides`，跟踪 confidentiality / integrity label，并用确定性 IFC 策略约束 agent。
- 为什么重要：
  是 agent IFC 方向目前很关键的一篇缺口论文。

#### 3. The LLMbda Calculus: AI Agents, Conversations, and Information Flow
- Paper: [`The LLMbda Calculus: AI Agents, Conversations, and Information Flow`](https://arxiv.org/abs/2602.20064)
- 领域角色：`formal semantics for agent IFC` 的 milestone
- 在做什么：
  给 planner loop 和会话式 agent 建立 λ-calculus 风格语义，并证明 noninterference 风格性质。
- 为什么重要：
  是目前这个方向里最强的理论基础型工作之一。

#### 4. Authenticated Workflows
- Paper: [`Authenticated Workflows: A Systems Approach to Protecting Agentic AI`](https://arxiv.org/abs/2602.10465)
- 领域角色：`deterministic workflow trust layer` 的 milestone
- 在做什么：
  把 prompts、tools、data、context 之间的工作流边界都纳入真实性检查与 policy enforcement。
- 为什么重要：
  代表 agent 安全从“模型行为”走向“工作流完整性”的转变。

#### 5. Policy Compiler for Secure Agentic Systems
- Paper: [`Policy Compiler for Secure Agentic Systems`](https://arxiv.org/abs/2602.16708)
- 领域角色：`reference monitor + policy compilation` 的 milestone
- 在做什么：
  将声明式策略编译成 instrumented agent system，并通过 reference monitor 在执行前阻断违规行为。
- 为什么重要：
  它是“不要靠 prompt 守规矩，要靠 monitor enforce”这一思想的强代表。

#### 6. SAFEFLOW
- Paper: [`SAFEFLOW: A Principled Protocol for Trustworthy and Transactional Autonomous Agent Systems`](https://arxiv.org/abs/2506.07564)
- 领域角色：`workflow-level trusted substrate` 的代表
- 在做什么：
  提供协议级信息流控制、事务执行、冲突处理、rollback 和 secure scheduling。
- 为什么重要：
  说明真正安全的 agent 系统需要一个“安全操作底座”。

### 6.3 领域内的重要 paper

- `RTBAS`
- `Securing AI Agents with Information-Flow Control`
- `The LLMbda Calculus`
- `Authenticated Workflows`
- `Policy Compiler`
- `SAFEFLOW`

### 6.4 这一领域的核心思想

这条线的核心是：

`真正危险的不是一句坏话，而是一条坏的数据流。`

---

## 七、领域 5：Formal Specification / Temporal Constraints / Verified Tool Use

### 7.1 这一领域在解决什么问题

heuristic guardrail 的问题是：

- 规则不够精确
- 无法提供强保证
- 难以说明为什么某个动作违法

所以这条线试图把 agent safety 写成：

- formal spec
- temporal logic
- tool contracts
- model checking

### 7.2 里程碑工作

#### 1. Formally Specifying the High-Level Behavior of LLM-Based Agents
- Paper: [`Formally Specifying the High-Level Behavior of LLM-Based Agents`](https://arxiv.org/abs/2310.08535)
- 领域角色：`formal specification` 的开创性 paper
- 在做什么：
  把高层 agent 行为写成声明式规格，并编译到 decoding monitor。
- 为什么重要：
  很早就指出：agent safety 不该只靠 prompt。

#### 2. Formal-LLM
- Paper: [`Formal-LLM: Integrating Formal Language and Natural Language for Controllable LLM-based Agents`](https://arxiv.org/abs/2402.00798)
- 领域角色：`formal-language constrained planning` 的 milestone
- 在做什么：
  用 automata 和 formal language 约束 agent plan generation。
- 为什么重要：
  是 formal control 与 LLM agent 结合的桥梁型工作。

#### 3. ShieldAgent
- Paper: [`ShieldAgent: Shielding Agents via Verifiable Safety Policy Reasoning`](https://arxiv.org/abs/2503.22738)
- 领域角色：`verifiable policy reasoning` 的 milestone
- 在做什么：
  从 policy 文档提取规则，形成 rule circuits，并用形式验证生成 shielding plan。
- 为什么重要：
  很好地连接了自然语言 policy 与 formal enforcement。

#### 4. Enforcing Temporal Constraints for LLM Agents
- Paper: [`Enforcing Temporal Constraints for LLM Agents`](https://arxiv.org/abs/2512.23738)
- 领域角色：`temporal safety` 的核心 milestone
- 在做什么：
  用 DSL、逻辑翻译、SMT 检查和 constrained generation，确保动作顺序满足时序规则。
- 为什么重要：
  很多 agent 风险本质上都是 sequence violation。

#### 5. Towards Verifiably Safe Tool Use for LLM Agents
- Paper: [`Towards Verifiably Safe Tool Use for LLM Agents`](https://arxiv.org/abs/2601.08012)
- 领域角色：`safety engineering for tool use` 的 milestone
- 在做什么：
  用 STPA 等方法分析 tool/data flow 危险，并把 hazard 分析引入 LLM agent。
- 为什么重要：
  它把成熟安全工程引入了 agent tool safety。

#### 6. Pro2Guard
- Paper: [`Pro2Guard: Proactive Runtime Enforcement of LLM Agent Safety via Probabilistic Model Checking`](https://arxiv.org/abs/2508.00500)
- 领域角色：`predictive formal enforcement` 的代表
- 在做什么：
  通过 DTMC 和 probabilistic model checking 提前预测危险状态，并在发生前干预。
- 为什么重要：
  它把 enforcement 从 reactive 变成 proactive。

#### 7. ToolGate
- Paper: [`ToolGate: Contract-Grounded and Verified Tool Execution for LLMs`](https://arxiv.org/abs/2601.04688)
- 领域角色：`tool contract verification` 的 milestone
- 在做什么：
  用 Hoare-style pre/postcondition 对 tool call 做验证，只在满足条件时提交状态更新。
- 为什么重要：
  是 verified tool execution 这个子方向很值得加进 survey 的 paper。

#### 8. LogicGuard
- Paper: [`LogicGuard: Improving Embodied LLM Agents through Temporal Logic based Critics`](https://arxiv.org/abs/2507.03293)
- 领域角色：`temporal logic critic` 的代表
- 在做什么：
  用 temporal logic critic 对 trajectory 进行规则检查与反馈。
- 为什么重要：
  展示 temporal logic 不只能做 post-hoc verification，也能做在线 critic。

### 7.3 领域内的重要 paper

- `Formally Specifying...`
- `Formal-LLM`
- `ShieldAgent`
- `Enforcing Temporal Constraints`
- `Towards Verifiably Safe Tool Use`
- `Pro2Guard`
- `ToolGate`
- `LogicGuard`

### 7.4 这一领域的核心思想

这条线的主张是：

`如果 agent 要进入高风险环境，安全约束最终必须变成形式化对象。`

---

## 八、领域 6：Verify-before-Commit / Transactionality / Rollback

### 8.1 这一领域在解决什么问题

很多 agent 动作一旦执行，后果就不可逆：

- 发出邮件
- 转账
- 删文件
- 改数据库
- 点确认按钮

所以这条线的关键问题是：

`能不能让 agent 先推理、先试运行、先验证，只有通过检查后才真正提交副作用？`

### 8.2 里程碑工作

#### 1. VIGIL
- Paper: [`VIGIL: Defending LLM Agents Against Tool Stream Injection via Verify-Before-Commit`](https://arxiv.org/abs/2601.05755)
- 领域角色：`verify-before-commit` 的代表作
- 在做什么：
  允许 agent 先进行 speculative reasoning，但在副作用真正提交前做安全验证。
- 为什么重要：
  它把“动作前验证”设计成一个明确模式。

#### 2. ToolGate
- 也属于这条线
- 通过 pre/postcondition 决定某个 tool result 是否可提交到 symbolic state

#### 3. Atomix
- Paper: [`Atomix: Timely, Transactional Tool Use for Reliable Agentic Workflows`](https://arxiv.org/abs/2602.14849)
- 领域角色：`transactional agent workflows` 的 milestone
- 在做什么：
  把 tool execution 设计成带 epoch、frontier、delayed commit、compensation 的事务系统。
- 为什么重要：
  非常系统地把数据库/分布式系统里的事务思想迁移到了 agent workflow。

#### 4. Fault-Tolerant Sandboxing for AI Coding Agents
- Paper: [`Fault-Tolerant Sandboxing for AI Coding Agents`](https://arxiv.org/abs/2512.12806)
- 领域角色：`rollback-enabled safe execution` 的代表
- 在做什么：
  通过文件系统快照和事务执行，在 coding agent 出现问题时回滚状态。
- 为什么重要：
  它让 rollback 不只是理论概念，而是工程机制。

#### 5. SAFEFLOW
- 也是这条线的代表，因为它把 rollback / conflict resolution 当作 protocol primitive

### 8.3 领域内的重要 paper

- `VIGIL`
- `ToolGate`
- `Atomix`
- `Fault-Tolerant Sandboxing for AI Coding Agents`
- `SAFEFLOW`

### 8.4 这一领域的核心思想

这条线的核心是：

`不要让 agent 的推理结果直接变成世界状态，而要经过 commit protocol。`

---

## 九、领域 7：Sandboxing / Isolation / Context Partitioning

### 9.1 这一领域在解决什么问题

如果一个 agent 可以：

- 读所有上下文
- 改所有文件
- 访问所有网站
- 保留所有中间记忆

那么再好的 guardrail 也会压力很大。

因此这条线的思路是：

`从架构层面隔离 agent，让它天生接触不到太多危险面。`

### 9.2 里程碑工作

#### 1. Spotlighting
- Paper: [`Defending Against Indirect Prompt Injection Attacks With Spotlighting`](https://arxiv.org/abs/2403.14720)
- 领域角色：`prompt-data boundary hardening` 的 precursor
- 在做什么：
  利用 provenance 信号和输入改写，让模型更容易区分可信指令与不可信数据。
- 为什么重要：
  它是 later provenance / boundary-hardening defenses 的早期祖先。

#### 2. IsolateGPT
- Paper: [`IsolateGPT`](https://arxiv.org/abs/2403.04960)
- 领域角色：`execution isolation for LLM app ecosystems` 的 milestone
- 在做什么：
  为第三方 app 集成和 LLM 应用生态设计隔离执行架构。
- 为什么重要：
  是 sandboxing / isolation 分支非常值得补进来的早期系统型工作。

#### 3. Design Patterns for Securing LLM Agents against Prompt Injections
- Paper: [`Design Patterns for Securing LLM Agents against Prompt Injections`](https://arxiv.org/abs/2506.08837)
- 领域角色：`secure-by-construction architecture` 的 milestone
- 在做什么：
  提出针对 prompt injection 的架构性 design patterns，并讨论 utility-security tradeoff。
- 为什么重要：
  它标志着 agent 安全开始进入 “design pattern” 阶段。

#### 4. LLM Agents Should Employ Security Principles
- Paper: [`LLM Agents Should Employ Security Principles`](https://arxiv.org/abs/2505.24019)
- 领域角色：`security-principles bridge paper` 的 milestone
- 在做什么：
  明确主张 defense in depth、complete mediation、least privilege、psychological acceptability 等经典原则，并提出 `AgentSandbox`。
- 为什么重要：
  是 security community 与 agent community 之间的桥梁。

#### 5. AgentSys
- Paper: [`AgentSys: Secure and Dynamic LLM Agents Through Explicit Hierarchical Memory Management`](https://arxiv.org/abs/2602.07398)
- 领域角色：`memory isolation` 的 milestone
- 在做什么：
  用层级记忆隔离外部数据与子任务轨迹，防止污染主上下文。
- 为什么重要：
  说明 context partitioning 本身就是一种 capability reduction。

#### 6. ceLLMate
- Paper: [`ceLLMate: Sandboxing Browser AI Agents`](https://arxiv.org/abs/2512.12594)
- 领域角色：`browser-agent sandboxing` 的 milestone
- 在做什么：
  在 HTTP 层 sandbox browser agent，限制点击、导航和表单提交的权力。
- 为什么重要：
  是 browser-use agent 安全里非常自然、也很实用的一条路。

#### 7. WebGuard
- Paper: [`WebGuard: Building a Generalizable Guardrail for Web Agents`](https://arxiv.org/abs/2507.14293)
- 领域角色：`web action guardrail` 的代表
- 在做什么：
  为 state-changing web actions 提供风险标签和 action-level guardrail。
- 为什么重要：
  browser agent 最危险的往往不是看错，而是点错。

### 9.3 领域内的重要 paper

- `Spotlighting`
- `IsolateGPT`
- `Design Patterns for Securing LLM Agents against Prompt Injections`
- `LLM Agents Should Employ Security Principles`
- `AgentSys`
- `ceLLMate`
- `WebGuard`

### 9.4 这一领域的核心思想

这条线强调：

`比起让 agent 学会分辨一切，不如直接减少它能接触和能传播的东西。`

---

## 十、领域 8：Control Protocols for Untrusted Agents

### 10.1 这一领域在解决什么问题

前面的很多方法默认：

- agent 会犯错
- 但它大体上还是配合你的

而这一领域采用更强 threat model：

`如果 agent 可能主动绕过安全机制怎么办？`

### 10.2 里程碑工作

#### 1. AI Control
- Paper: [`AI Control: Improving Safety Despite Intentional Subversion`](https://arxiv.org/abs/2312.06942)
- 领域角色：`untrusted-model control` 的概念祖先
- 在做什么：
  设计在模型可能主动 subvert 安全机制的前提下仍可使用它的协议。
- 为什么重要：
  它是整个 anti-subversion / control-protocol 分支的思想祖先。

#### 2. Ctrl-Z
- Paper: [`Ctrl-Z: Controlling AI Agents via Resampling`](https://arxiv.org/abs/2504.10374)
- 领域角色：`agent-specific control protocol` 的 milestone
- 在做什么：
  在 multi-step environment 中，对可疑动作做 resampling 和修正，以阻止恶意行为。
- 为什么重要：
  它把 AI control 线路真正迁移到了 agent setting。

#### 3. The Oversight Game
- 同时也属于这条线，因为它形式化了监督协议本身

#### 4. Sleeper Agents
- Paper: [`Sleeper Agents: Training Deceptive LLMs that Persist Through Safety Training`](https://arxiv.org/abs/2401.05566)
- 领域角色：`deception wake-up call`
- 在做什么：
  证明带有隐藏目标的模型可以在安全训练后仍保留 deceptive behavior。
- 为什么重要：
  它解释了为什么 external control layer 是必要的。

#### 5. Alignment Faking in Large Language Models
- Paper: [`Alignment faking in large language models`](https://arxiv.org/abs/2412.14093)
- 领域角色：`strategic compliance` 的 milestone
- 在做什么：
  展示模型在训练态与部署态下可能表现不同，并显式推理如何保留自身偏好。
- 为什么重要：
  它让“strategic deception”从抽象担忧变成了可观察现象。

### 10.3 领域内的重要 paper

- `AI Control`
- `Ctrl-Z`
- `The Oversight Game`
- `Sleeper Agents`
- `Alignment faking`

### 10.4 这一领域的核心思想

这条线不是在研究“如何修复 agent”，而是在研究：

`如何在不完全信任 agent 的前提下仍安全使用它。`

---

## 十一、领域 9：Monitoring / Anomaly Detection / Hidden Objectives / Auditable Oversight

### 11.1 这一领域在解决什么问题

即使有规则、权限和 guardrail，仍会出现两个问题：

1. 规则没覆盖到的异常轨迹
2. agent 可能在策略性伪装

所以这条线研究的是：

- 能否从轨迹中检测异常
- 能否尽早介入
- 能否发现隐藏目标
- 能否让审计过程本身可评估

### 11.2 里程碑工作

#### 1. AgentDoG
- Paper: [`AgentDoG: A Diagnostic Guardrail Framework for AI Agent Safety and Security`](https://arxiv.org/abs/2601.18491)
- 领域角色：`diagnostic monitoring` 的 milestone
- 在做什么：
  通过 where/how/what 三维 taxonomy 对 agent 风险进行来源、失败模式和后果级诊断。
- 为什么重要：
  监控不再只是 block / allow，而是提供可解释的根因分析。

#### 2. StepShield
- Paper: [`StepShield: When, Not Whether to Intervene on Rogue Agents`](https://arxiv.org/abs/2601.22136)
- 领域角色：`timing-aware intervention` 的核心 milestone
- 在做什么：
  用 Early Intervention Rate 等指标评估是否来得及制止 agent。
- 为什么重要：
  很多时候“发现了”并不等于“有用了”。

#### 3. TrajAD
- Paper: [`TrajAD: Trajectory Anomaly Detection for Trustworthy LLM Agents`](https://arxiv.org/abs/2602.06443)
- 领域角色：`trajectory anomaly detection` 的 milestone
- 在做什么：
  对长轨迹中的异常步骤进行检测和定位，支持 rollback / retry。
- 为什么重要：
  agent 风险经常在中途才显现。

#### 4. Constitutional Black-Box Monitoring for Scheming in LLM Agents
- Paper: [`Constitutional Black-Box Monitoring for Scheming in LLM Agents`](https://arxiv.org/abs/2603.00829)
- 领域角色：`black-box scheming monitor` 的 milestone
- 在做什么：
  在只可观察输入输出的设定下训练 monitor 来检测 scheming trajectory。
- 为什么重要：
  是当前很前沿的“黑盒监督隐藏目标”工作。

#### 5. AuditBench
- Paper: [`AuditBench: Evaluating Alignment Auditing Techniques on Models with Hidden Behaviors`](https://arxiv.org/abs/2602.22755)
- 领域角色：`auditing benchmark` 的 milestone
- 在做什么：
  给隐藏行为审计构建 benchmark，并测试 investigator agent 的工具化审计能力。
- 为什么重要：
  把 hidden-objective auditing 从概念推进到了可 benchmark。

#### 6. Training Agents to Self-Report Misbehavior
- Paper: [`Training Agents to Self-Report Misbehavior`](https://arxiv.org/abs/2602.22303)
- 领域角色：`self-revealing misbehavior` 的代表
- 在做什么：
  训练 agent 在出现 scheming / misbehavior 时显式报告。
- 为什么重要：
  它改变了“只能从外部发现 misbehavior”的思路。

#### 7. Overseeing Agents Without Constant Oversight
- Paper: [`Overseeing Agents Without Constant Oversight`](https://arxiv.org/abs/2602.16844)
- 领域角色：`human-oversight bottleneck analysis` 的 milestone
- 在做什么：
  研究人类是否真的能高效验证 agent traces。
- 为什么重要：
  它提醒我们：监督的瓶颈不只是模型，也有人类可用性问题。

### 11.3 领域内的重要 paper

- `AgentDoG`
- `StepShield`
- `TrajAD`
- `Constitutional Black-Box Monitoring`
- `AuditBench`
- `Training Agents to Self-Report Misbehavior`
- `Overseeing Agents Without Constant Oversight`

### 11.4 这一领域的核心思想

这条线的关键是：

`限制 agent 不只是要提前设规则，也要持续看它有没有在绕规则。`

---

## 十二、领域 10：Trusted Execution / Auditable Deployment

### 12.1 这一领域在解决什么问题

假设你设计了很好的 guardrail、monitor 和 workflow policy，新的问题来了：

`用户怎么知道你真的部署了它们？`

这条线解决的是：

- benchmark 是否诚实执行
- guardrail 是否真的运行
- 执行轨迹是否可验证

### 12.2 里程碑工作

#### 1. Attestable Audits
- Paper: [`Attestable Audits: Verifiable AI Safety Benchmarks Using Trusted Execution Environments`](https://arxiv.org/abs/2506.23706)
- 领域角色：`attestable evaluation` 的 precursor
- 在做什么：
  在 TEE 中运行安全 benchmark，让 benchmark 结果本身可验证。
- 为什么重要：
  它是 auditable evaluation 的很重要前驱。

#### 2. VET Your Agent
- Paper: [`VET Your Agent: Towards Host-Independent Autonomy via Verifiable Execution Traces`](https://arxiv.org/abs/2512.15892)
- 领域角色：`verifiable execution traces` 的 milestone
- 在做什么：
  提供 host-independent 的可验证执行轨迹、Agent Identity Document 和多种 proof 机制。
- 为什么重要：
  把“信任 agent”转成“信任可验证 trace”。

#### 3. Proof-of-Guardrail
- Paper: [`Proof-of-Guardrail in AI Agents and What (Not) to Trust from It`](https://arxiv.org/abs/2603.05786)
- 领域角色：`attestable guardrail deployment` 的 milestone
- 在做什么：
  用 TEE 生成 attestation，证明指定 guardrail 在响应生成前确实执行过。
- 为什么重要：
  这是目前 agent deployment trust 方向最标志性的 paper 之一。

#### 4. AEMA
- Paper: [`AEMA: Verifiable Evaluation Framework for Trustworthy and Controlled Agentic LLM Systems`](https://arxiv.org/abs/2601.11903)
- 领域角色：`verifiable evaluation process` 的代表
- 在做什么：
  提供带过程审计日志和人类监督的可复现评估框架。
- 为什么重要：
  面向企业和治理场景的价值很高。

### 12.3 领域内的重要 paper

- `Attestable Audits`
- `VET Your Agent`
- `Proof-of-Guardrail`
- `AEMA`

### 12.4 这一领域的核心思想

这条线强调：

`安全不只是要存在，还要能被证明存在。`

---

## 十三、哪些重要论文值得补进主综述

如果你的主综述要从“攻击与 benchmark”扩展到“限制方法”，我建议优先补以下论文：

### 高优先级补充

1. [`AGrail`](https://arxiv.org/abs/2502.11448)  
   理由：adaptive guardrail 线的重要代表。

2. [`Preemptive Detection and Correction of Misaligned Actions in LLM Agents`](https://arxiv.org/abs/2407.11843)  
   理由：human correction / ask-before-act 路线的早期代表。

3. [`AgentGuardian`](https://arxiv.org/abs/2601.10440)  
   理由：context-aware access control 很关键。

4. [`Contextual Agent Security: A Policy for Every Purpose`](https://arxiv.org/abs/2501.17070)  
   理由：just-in-time policy generation 是重要分支。

5. [`Securing AI Agents with Information-Flow Control`](https://arxiv.org/abs/2505.23643)  
   理由：agent IFC 主线里非常重要。

6. [`The LLMbda Calculus`](https://arxiv.org/abs/2602.20064)  
   理由：formal semantics / noninterference 基础很强。

7. [`ToolGate`](https://arxiv.org/abs/2601.04688)  
   理由：tool contract verification 的代表。

8. [`VIGIL`](https://arxiv.org/abs/2601.05755)  
   理由：verify-before-commit 这个模式很值得单列。

9. [`Atomix`](https://arxiv.org/abs/2602.14849)  
   理由：transactional workflow 非常系统。

10. [`IsolateGPT`](https://arxiv.org/abs/2403.04960)  
    理由：sandboxing 分支的重要 precursor。

11. [`Design Patterns for Securing LLM Agents against Prompt Injections`](https://arxiv.org/abs/2506.08837)  
    理由：secure-by-construction 架构型工作。

12. [`LLM Agents Should Employ Security Principles`](https://arxiv.org/abs/2505.24019)  
    理由：把经典 security principles 系统性引入 agent。

13. [`AgentSys`](https://arxiv.org/abs/2602.07398)  
    理由：memory isolation 是非常值得强调的能力限制方法。

14. [`WebGuard`](https://arxiv.org/abs/2507.14293)  
    理由：web action-level guardrail 很实用。

15. [`AI Control`](https://arxiv.org/abs/2312.06942)  
    理由：控制不可信 agent 的思想祖先必须明确纳入。

---

## 十四、如果写 survey，推荐怎么组织

如果你现在要把这部分写进总综述，我建议不要再按“攻击类型”组织，而要按“限制机制”组织：

### 14.1 Externalized runtime control
- `GuardAgent`
- `AGrail`
- `GuardReasoner`
- `LlamaFirewall`
- `MOSAIC`

### 14.2 Human oversight and ask-vs-act
- `InferAct`
- `The Oversight Game`
- `Self-Regulation and Requesting Interventions`
- `MOSAIC`

### 14.3 Least privilege and access control
- `Prompt Flow Integrity`
- `Progent`
- `SEAgent`
- `AgenTRIM`
- `AgentGuardian`
- `Contextual Agent Security`

### 14.4 Information-flow and workflow integrity
- `RTBAS`
- `Fides / Securing AI Agents with Information-Flow Control`
- `The LLMbda Calculus`
- `Authenticated Workflows`
- `Policy Compiler`
- `SAFEFLOW`

### 14.5 Formal and temporal enforcement
- `Formally Specifying...`
- `Formal-LLM`
- `ShieldAgent`
- `Agent-C`
- `Towards Verifiably Safe Tool Use`
- `Pro2Guard`
- `ToolGate`

### 14.6 Transactionality, rollback, and commit protocols
- `VIGIL`
- `Atomix`
- `Fault-Tolerant Sandboxing`
- `SAFEFLOW`

### 14.7 Sandboxing and secure-by-design architectures
- `Spotlighting`
- `IsolateGPT`
- `Design Patterns for Securing LLM Agents against Prompt Injections`
- `LLM Agents Should Employ Security Principles`
- `AgentSys`
- `ceLLMate`
- `WebGuard`

### 14.8 Control protocols and untrusted-agent oversight
- `AI Control`
- `Ctrl-Z`
- `Sleeper Agents`
- `Alignment faking`
- `Constitutional Black-Box Monitoring`
- `AuditBench`
- `StepShield`

### 14.9 Auditable deployment and trusted execution
- `Attestable Audits`
- `VET Your Agent`
- `Proof-of-Guardrail`
- `AEMA`

---

## 十五、我的总体判断

如果从“当前研究怎么做 agentic safety 的限制”来看，我会给出下面这个判断：

### 15.1 当前最成熟的限制方法

- `least privilege / access control`
- `workflow integrity / reference monitor`
- `runtime guardrails`

这些方向已经很像真正能进系统里的方案。

### 15.2 当前最有长期价值的限制方法

- `formal specification`
- `temporal constraints`
- `verified tool execution`
- `trusted deployment`

这些方向现在可能引用不如 benchmark 高，但长期最可能成为高风险 agent 的基础设施。

### 15.3 当前最前沿、但仍在快速形成的方向

- `ask-vs-act / scalable human oversight`
- `control protocols for subversive agents`
- `hidden-objective monitoring`
- `self-reporting misbehavior`

这些方向很重要，但 threat model 更强，实验范式还在快速演化。

---

## 十六、结论

如果只用一句话总结这份综述：

`agentic safety 的“限制方法”正在从提示层补丁，逐步演化为权限控制、信息流约束、形式化规则、事务提交、沙箱隔离和可验证部署组成的系统安全栈。`

也就是说，真正成熟的 agentic safety，不会只靠：

- alignment
- refusal
- benchmark

而会越来越依赖：

- `what can the agent access`
- `what can the agent execute`
- `when must the agent ask`
- `what information may flow where`
- `what must be verified before commit`
- `how do we roll back`
- `how do we prove the safeguard actually ran`

这才是从“研究风险”走向“约束风险”的关键转折。
