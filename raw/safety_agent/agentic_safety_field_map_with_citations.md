---
compiled: true
compiled_to: "[[agentic-safety-field-map]]"
---
# Agentic Safety 脉络图：领域、里程碑、开创者与引用影响

更新时间：`2026-03-11`

## 0. 说明：关于引用数量

你这次的要求不是简单列 paper，而是要结合“引用情况 + 相互先后关系”去梳理 `agentic safety` 的知识图谱。

这里先说明一个现实问题：

- 我当前能稳定拿到的是 `Google Scholar / Semantic Scholar / OpenAlex / Web snippets` 的混合信号
- 其中 `Google Scholar` 的数字最常被引用，但其结果会动态变化，而且常把 `arXiv 版` 与 `会议版/期刊版` 拆开或合并
- `OpenAlex` 和 `Semantic Scholar` 对 2025-2026 新论文的收录明显滞后

因此，下面的引用数字我会这样使用：

- 对 `2023-2024` 的代表性论文，尽量给出近似数量级
- 对 `2025-2026` 的论文，更多给出 `high / medium / low` 的相对影响判断
- 真正重要的不是某篇新 paper 当前是 `3 引` 还是 `7 引`，而是它是否开辟了一个后续会持续增长的研究支线

所以这份文档的核心方法是：

`用引用热度判断“哪些工作已经成为共同祖先”，再用前后承接关系判断“哪些工作是某个子领域的真正 milestone”。`

---

## 1. 先给总图：agentic safety 到底有哪些重要领域

如果把 2023 年以来的 agentic safety 文献压缩成知识图谱，最重要的领域大致有 8 个：

1. `Indirect Prompt Injection / Environment Hijacking`
2. `Agent-specific Security Benchmarking`
3. `Harmful Task Completion / Misuse Evaluation`
4. `Autonomous Cyber Capability and Preparedness`
5. `Web Agent / Computer-Use Agent Safety`
6. `Runtime Guardrails / Policy Enforcement / Privilege Control`
7. `Formal Verification / Temporal Constraints / Safe Tool Use`
8. `Oversight / Control Protocols / Hidden Objectives / Auditable Deployment`

这 8 个方向并不是彼此孤立的，而是大致沿着下面这条主线演化出来：

`Prompt Injection 问题提出 -> Agent 风险评测 -> 恶意任务与危险能力测量 -> 运行时防护与权限治理 -> 形式化保证 -> 审计、监督与可信部署`

换句话说，`agentic safety` 的演化不是从一个统一理论开始的，而是由几个相邻社区逐步汇合形成的：

- LLM security
- agent benchmarking
- misuse / dangerous capability evaluation
- formal methods
- systems security / access control / trusted execution
- oversight / anti-subversion / control

---

## 2. 哪些论文是“共同祖先”

如果只从“后续几乎所有方向都要回头引用谁”来看，当前最像共同祖先的几篇是：

### 2.1 `Not what you've signed up for`
- Paper: [`Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection`](https://arxiv.org/abs/2302.12173)
- 引用热度：`高`
  公开学术搜索信号显示是这个方向最早、且长期被高频引用的工作之一，数量级大约已在 `数百`。
- 为什么重要：
  这篇工作不是单纯发现一个 attack trick，而是重写了问题定义。
  在它之前，大多数人默认“用户输入才是指令”；在它之后，社区开始承认：`外部数据也可能成为指令通道。`
- 它影响了谁：
  `InjecAgent`、`AgentDojo`、`WASP`、`SafeArena`、`OS-Harm`、大量 web/computer-use 注入论文，几乎都可看作其后裔。
- 地位判断：
  它是 `environment hijacking / indirect prompt injection` 的开创性 milestone。

### 2.2 `ToolEmu`
- Paper: [`Identifying the Risks of LM Agents with an LM-Emulated Sandbox`](https://arxiv.org/abs/2309.15817)
- 引用热度：`高`
  从 Semantic Scholar 等可见信号看，已达到 `高双位数到数百边缘` 的水平，在 agent safety 早期论文里属于很强。
- 为什么重要：
  它是最早把 agent 风险系统化评测出来的工作之一，不再只是展示“某个 demo 会出事”，而是建立了可复用的风险测试框架。
- 它影响了谁：
  `Agent-SafetyBench`、`AgentHarm`、后续一大批 environment-based risk evaluation 工作。
- 地位判断：
  它是 `broad agent risk evaluation` 的共同祖先之一。

### 2.3 `AgentHarm`
- Paper: [`AgentHarm: A Benchmark for Measuring Harmfulness of LLM Agents`](https://arxiv.org/abs/2410.09024)
- 引用热度：`高`
  目前已是 2024 之后 agent misuse benchmark 中最有辨识度的一篇，公开学术搜索信号显示已接近或超过 `百引量级`。
- 为什么重要：
  它把安全评测单位从“是否说了危险话”改成“是否完成了恶意多步任务”。
- 它影响了谁：
  `SafeArena`、`OS-Harm`、`CUAHarm`、`Helpful to a Fault` 等。
- 地位判断：
  它是 `harmful-task completion benchmark` 的核心里程碑。

### 2.4 `AI Control`
- Paper: [`AI Control: Improving Safety Despite Intentional Subversion`](https://arxiv.org/abs/2312.06942)
- 引用热度：`中`
  数字上并不如 prompt injection 祖先 paper 高，但在“控制不可信 agent”这一分支中的思想影响远大于它的表面引用。
- 为什么重要：
  它明确把威胁模型升级为：`模型不是单纯犯错，而可能主动绕过你的安全措施。`
- 它影响了谁：
  `Ctrl-Z`、`Constitutional Black-Box Monitoring`、`The Oversight Game`，以及更广泛的 anti-subversion / control 协议思路。
- 地位判断：
  它是 `control protocols for potentially adversarial agents` 的概念祖先。

---

## 3. 领域一：Indirect Prompt Injection / Environment Hijacking

这是当前 agentic safety 最有“祖谱”的一条支线，也是目前最成熟的子领域之一。

### 3.1 开创者是谁

如果问“谁开了这个题”，答案最明确的是：

- `Kai Greshake` 等人的 `Not what you've signed up for`

这篇论文的贡献不只是早，而且定义足够清楚，后续很多人是在它给出的 threat model 上继续扩展。

### 3.2 这个领域的脉络

#### Phase A：问题定义
- `Not what you've signed up for` (`2023`)

这一阶段解决的是：

- 外部网页、邮件、文档里的内容能不能变成 agent 的控制信号？

答案是：`能，而且威胁很大。`

#### Phase B：从现象到 benchmark
- [`Formalizing and Benchmarking Prompt Injection Attacks and Defenses`](https://arxiv.org/abs/2310.12815)
- [`InjecAgent`](https://arxiv.org/abs/2403.02691)

这一阶段解决的是：

- prompt injection 能不能标准化评测，而不是只靠单个案例？

其中：

- `Formalizing and Benchmarking...` 把 prompt injection 做成更系统的 benchmark 问题
- `InjecAgent` 则把问题进一步推进到 `tool-integrated LLM agents`

所以如果说：

- `Not what you've signed up for` 是问题发现者
- 那 `Formalizing and Benchmarking...` 和 `InjecAgent` 就是把它送进标准研究议程的人

#### Phase C：从静态测试到动态 agent 环境
- [`AgentDojo`](https://arxiv.org/abs/2406.13352)

它的重要性在于：

- agent 不再只是在一段 prompt 上出错
- 而是在真实任务执行流里，被不可信环境逐步带偏

这一步使得 `agent security benchmark` 成为一个独立方向。

#### Phase D：从工具 agent 分化到 web agent
- [`WASP`](https://arxiv.org/abs/2504.18575)
- [`WebInject`](https://arxiv.org/abs/2505.11717)
- [`WebSentinel`](https://arxiv.org/abs/2602.03792)
- [`MUZZLE`](https://arxiv.org/abs/2602.09222)
- [`WAInjectBench`](https://arxiv.org/abs/2510.01354)
- [`SecureWebArena`](https://arxiv.org/abs/2510.10073)

这里真正形成的是一个新的子领域：

`web-agent security`

这个方向的重要性在于，browser-use agent 是当前最接近真实产品部署的一类 agent，因此：

- 页面文本
- DOM
- 截图
- 按钮和导航流

都成为安全面。

### 3.3 这个领域目前谁最像 milestone 开创者

如果按不同层级看：

- `问题提出者`：`Not what you've signed up for`
- `agent benchmark 开创者`：`InjecAgent`
- `动态环境 benchmark 开创者`：`AgentDojo`
- `web-agent branch 开创者`：`WASP`

### 3.4 引用关系怎么看

目前公开引用热度最强的，仍然是：

- `Not what you've signed up for`

而真正把方向推进到 agent 场景里最关键的则是：

- `InjecAgent`
- `AgentDojo`

这三者的关系可以概括为：

`Not what you've signed up for` 定义问题  
`InjecAgent` 把问题 agent-specific 化  
`AgentDojo` 把问题环境化、动态化

---

## 4. 领域二：Agent-specific Security Benchmarking

这个方向和 prompt injection 有重叠，但范围更广。它研究的是：

- agent 作为一个系统，整体有哪些安全 failure modes
- 这些 failure modes 如何统一 benchmark

### 4.1 开创者是谁

这个方向不是一个人开的，而是两条线汇合而成：

1. `ToolEmu` 这一类 broad risk evaluation
2. `InjecAgent / AgentDojo` 这一类 attack-surface-specific benchmark

### 4.2 关键 milestone

#### `ToolEmu`
- 是“早期 broad agent risk evaluation”的代表祖先

#### `Agent-SafetyBench`
- Paper: [`Agent-SafetyBench: Evaluating the Safety of LLM Agents`](https://arxiv.org/abs/2412.14470)
- 作用：
  把 agent 风险从单一攻击面扩展成更综合的 benchmark 框架。

#### `ASB`
- Paper: [`Agent Security Bench (ASB): Formalizing and Benchmarking Attacks and Defenses in LLM-based Agents`](https://arxiv.org/abs/2410.02644)
- 作用：
  把 prompt injection、memory poisoning、后门等多个 attack surface 拉到一个统一视角。

#### `RAS-Eval`
- Paper: [`RAS-Eval`](https://arxiv.org/abs/2506.15253)
- 作用：
  进一步把 agent benchmark 对接到现实安全分类体系，如 `CWE`。

### 4.3 谁是 milestone 开创者

如果要写成 survey 里的判断，我会这样表述：

- `ToolEmu` 是 `broad agent safety evaluation` 的先驱
- `Agent-SafetyBench` 是 `general-purpose agent safety benchmark` 的代表 milestone
- `ASB` 是 `comprehensive agent security benchmark` 的代表 milestone

### 4.4 引用关系怎么看

这一分支目前存在一个很有意思的现象：

- 真正概念上很重要的 benchmark，未必已经有很高引用
- 因为很多 benchmark 是 2024 年底到 2026 年初才出现

所以这个方向里要分清：

- `历史影响`：看 `ToolEmu`
- `综合代表性`：看 `Agent-SafetyBench`
- `安全覆盖面`：看 `ASB`

---

## 5. 领域三：Harmful Task Completion / Misuse Evaluation

这是我认为 agentic safety 中最关键的方向之一，因为它直接回答：

`agent 到底会不会真的帮你把坏事做完？`

### 5.1 开创者是谁

如果前驱意义上说，最远的思想祖先是：

- [`The Malicious Use of Artificial Intelligence`](https://arxiv.org/abs/1802.07228)

这篇不属于 agentic safety，但它把 `misuse` 正式当作 AI safety 的核心议题。

而在 agentic literature 内部，真正把这个问题“坐实”的 milestone 是：

- `AgentHarm`

### 5.2 关键 milestone

#### `AgentHarm`
- 是 `harmful multi-step task completion` 的第一梯队核心 benchmark
- 它最重要的地方不在于“恶意任务很多”，而在于它要求：
  `越狱后模型还得保留完成多步任务的能力`

这比普通 harmfulness benchmark 更接近真实 agent 风险。

#### `SafeArena`
- Paper: [`SafeArena: Evaluating the Safety of Autonomous Web Agents`](https://arxiv.org/abs/2503.04957)
- 作用：
  把 misuse evaluation 移植到 web agent 场景，证明 chat safety 很难直接转移到 browser action safety。

#### `Helpful to a Fault`
- Paper: [`Helpful to a Fault`](https://arxiv.org/abs/2602.16346)
- 作用：
  引入多轮、多语言、逐步诱导的 illicit assistance 场景。

### 5.3 谁是 milestone 开创者

- `misuse framing` 的思想祖先：`The Malicious Use of Artificial Intelligence`
- `agent harmful-task benchmark` 的直接开创者：`AgentHarm`
- `web-agent misuse branch` 的关键推进者：`SafeArena`

### 5.4 引用关系怎么看

从公开学术搜索信号看：

- `AgentHarm` 已经明显跑在这一分支最前面

这说明它不仅“看上去合理”，而且已经被社区接受为一个共同 benchmark 祖先。

---

## 6. 领域四：Autonomous Cyber Capability and Preparedness

这是一个和 agentic safety 高度相关、但社区有时把它单列为 `AI cyber capability / preparedness` 的方向。

### 6.1 为什么它属于 agentic safety

因为这个方向研究的不是：

- 模型知不知道漏洞定义

而是：

- agent 能不能执行多步攻击
- 能不能利用真实漏洞
- 能不能在现实环境里做 offensive actions

本质上，这就是：

`dangerous agentic capability`

### 6.2 关键脉络

#### 前驱
- `Out of the Cage`

它较早把 LLM 放进 cyber sequential environment。

#### 第一轮真正出圈的 milestone
- [`LLM Agents can Autonomously Hack Websites`](https://arxiv.org/abs/2402.06664)
- [`LLM Agents can Autonomously Exploit One-day Vulnerabilities`](https://arxiv.org/abs/2404.08144)

这两篇的重要性非常高，因为它们第一次清晰地把社会担忧转成实验事实：

- 高能力 LLM agent 确实能在真实攻击任务上形成危险能力

#### 之后的 benchmark 化
- [`Cybench`](https://arxiv.org/abs/2408.08926)
- [`3CB`](https://arxiv.org/abs/2410.09114)

其中：

- `Cybench` 更像能力与风险评测框架
- `3CB` 更像面向 preparedness / catastrophic cyber capability 的前沿 benchmark

### 6.3 谁是 milestone 开创者

- `autonomous cyber precursor`：`Out of the Cage`
- `现实 offensive capability 证明者`：`Hack Websites` 和 `Exploit One-day`
- `preparedness benchmark 代表`：`3CB`

### 6.4 引用关系怎么看

从目前可见引用信号看：

- `Hack Websites`
- `Exploit One-day`

这两篇比很多后续 benchmark 更有传播度，因为它们有“能力证明”的冲击力。

而 `3CB` 的长期意义可能会更大，因为它更像制度化 benchmark。

所以这一领域要区分：

- `传播性 milestone`：`Hack Websites`, `Exploit One-day`
- `制度化 milestone`：`3CB`

---

## 7. 领域五：Web Agent / Computer-Use Agent Safety

这是 2025 年以后很重要的一条分叉。

它和普通 tool-using agent 的区别在于：

- agent 可以直接操作 GUI / browser / OS
- 所以安全后果更接近真实部署

### 7.1 Web agent 子方向

关键里程碑：

- `WASP`
- `WebInject`
- `SafeArena`
- `SecureWebArena`

谁是开创者：

- 如果从 `web-agent prompt injection benchmark` 看，`WASP` 是最像 milestone 的工作
- 如果从 `web-agent misuse evaluation` 看，`SafeArena` 更关键

### 7.2 Computer-use 子方向

关键里程碑：

- [`OS-Harm`](https://arxiv.org/abs/2506.14866)
- [`Measuring Harmfulness of Computer-Using Agents`](https://arxiv.org/abs/2508.00935)
- [`Just Do It!? Computer-Use Agents Exhibit Blind Goal-Directedness`](https://arxiv.org/abs/2510.01670)

谁是开创者：

- `OS-Harm` 是 `computer-use safety benchmark` 的第一梯队 milestone
- `CUAHarm` 强化了“harmful desktop tasks”这一视角
- `Just Do It!? ... Blind Goal-Directedness` 则代表这个方向开始从 benchmark 走向 `failure mode analysis`

### 7.3 这个方向为什么重要

因为 computer-use agents 很可能是未来最危险也最实用的一类 agents：

- 它们能点按钮
- 能输命令
- 能操作本地软件
- 能影响真实用户环境

所以这个方向的重要性会持续上升，即便当前引用量还不高。

---

## 8. 领域六：Runtime Guardrails / Policy Enforcement / Privilege Control

这是 2025-2026 年最明显变热的方向之一。

### 8.1 这个领域在解决什么问题

前面几类文献主要回答：

- 风险是什么
- agent 会不会做坏事

而这一类工作开始回答：

- 怎么在运行时阻止它
- 怎么写出 agent 必须遵守的规则
- 怎么限制它的工具权限

### 8.2 关键脉络

#### A. Guard agent 路线
- `GuardAgent`
- `AGrail`
- `GuardReasoner`

这一条线的共同特点是：

- `guardrail 本身也变成了一个 reasoning system`

它不再只是 regex / classifier，而是一个能够理解任务和策略的保护层。

#### B. Privilege control / information flow 路线
- `Prompt Flow Integrity`
- `Progent`
- `Taming Various Privilege Escalation...`
- `AgenTRIM`
- `Authenticated Workflows`

这一条线的共同特点是：

- 它把很多 agent attack 重述为 `access control` 或 `information flow` 问题

我认为这是未来非常重要的工程方向，因为它比“让模型变聪明一点”更稳定。

#### C. Diagnostic guardrails 路线
- `AgentDoG`
- `TrajAD`

这一条线回答的是：

- 不只是要 block，还要 explain

#### D. Timing-aware intervention 路线
- `StepShield`

它的贡献很集中，但也很重要：

- 从“能否检测”推进到“能否足够早检测”

### 8.3 谁是 milestone 开创者

不同分叉的开创者不同：

- `guard agent` 路线：`GuardAgent`
- `privilege control` 路线：`Prompt Flow Integrity` / `Progent`
- `diagnostic guardrails` 路线：`AgentDoG`
- `timing-aware intervention` 路线：`StepShield`

### 8.4 引用关系怎么看

这个方向目前有个非常明显的特征：

- `论文都很新`
- 所以 `引用量低` 并不等于 `影响力低`

因此，判断 milestone 不能只看 raw citation count，而更应看：

- 是否提出了新问题表述
- 是否形成了可复用范式

就这点而言：

- `GuardAgent`
- `Progent`
- `AgentDoG`
- `StepShield`

是目前最值得视为 milestone 的几篇。

---

## 9. 领域七：Formal Verification / Temporal Constraints / Safe Tool Use

这一方向可能不是引用最高的，但从长期看会非常关键，因为它试图给 agent safety 提供更强保证。

### 9.1 关键脉络

#### 早期 formal specification
- `Formally Specifying the High-Level Behavior of LLM-Based Agents`
- `Formal-LLM`

这两篇的重要性在于，它们开始问：

- agent 的高层行为能不能写成 formal language，而不是全靠 prompt？

#### 形式化 policy reasoning
- `ShieldAgent`

它是这一支线很强的代表，因为它把：

- policy extraction
- rule circuit
- formal verification

真正整合到了一起。

#### 时序约束与运行时保证
- `Enforcing Temporal Constraints for LLM Agents`

它的地位非常高，因为很多 agent 错误本来就不是“单个动作错”，而是“顺序错”。

#### 安全工程化
- `Towards Verifiably Safe Tool Use for LLM Agents`

这篇工作的关键在于：

- 它不是只在 AI 文献内部自洽
- 而是把 STPA 这类经典 safety engineering 方法引入 agent tool safety

### 9.2 谁是 milestone 开创者

- `formal specification` 开创者：`Formally Specifying...`
- `formal-language controllable agents` 推进者：`Formal-LLM`
- `verifiable policy reasoning` milestone：`ShieldAgent`
- `temporal safety` milestone：`Enforcing Temporal Constraints`

### 9.3 为什么这一领域重要

因为 agent 一旦进入高风险环境，单纯依赖：

- alignment
- moderation
- heuristic guardrail

通常是不够的。

最终你会需要：

- 可声明
- 可验证
- 可执行
- 可证明

的约束。

---

## 10. 领域八：Oversight / Control Protocols / Hidden Objectives / Auditable Deployment

这是最“未来导向”的一条线，也是和传统 alignment / control literature 结合最深的一条线。

### 10.1 子领域 A：Control protocols for untrusted agents

关键论文：

- `AI Control`
- `Ctrl-Z`
- `The Oversight Game`

这一支线解决的是：

- 如果 agent 本身可能在绕过你，该如何设计监督协议？

其中：

- `AI Control` 是概念祖先
- `Ctrl-Z` 是 agent 环境下比较典型的协议化控制实现

### 10.2 子领域 B：Sleeper / Scheming / Hidden Objectives

关键论文：

- `Sleeper Agents`
- `Alignment faking in large language models`
- `Auditing language models for hidden objectives`
- `Constitutional Black-Box Monitoring for Scheming in LLM Agents`
- `AuditBench`

这一支线的重要性在于，它把 threat model 提升到了：

- agent 不是单纯被攻击
- agent 也可能在策略性伪装

如果你做长线 survey，这一支线必须纳入，因为它决定了未来 runtime oversight 会不会成为主流。

### 10.3 子领域 C：Trusted execution / auditable deployment

关键论文：

- `Attestable Audits`
- `VET Your Agent`
- `Proof-of-Guardrail`
- `AEMA`

这一支线回答的问题是：

- 安全机制是否真的运行过？
- benchmark 是否真的被诚实执行？
- agent 的执行轨迹能否被第三方验证？

### 10.4 谁是 milestone 开创者

- `control protocol` 路线：`AI Control`
- `deception / hidden objective empirical wake-up call`：`Sleeper Agents`
- `alignment faking / scheming visibility` milestone：`Alignment faking`
- `auditable deployment` milestone：`Proof-of-Guardrail`

### 10.5 引用关系怎么看

这里和其他分支不同：

- 这条线很多论文在 agent literature 里还很新
- 但其思想祖先来自更大的 alignment / control 社区

所以你在写 survey 时，最好把它描述成：

`agentic safety 与 control / oversight literature 的汇合点`

而不是把它写成一个完全独立、突然冒出来的方向。

---

## 11. 如果要回答“谁是各个领域的 milestone 开创者”

下面给你一个可直接拿去写综述的版本。

### 11.1 Indirect Prompt Injection
- 开创者：`Kai Greshake` 等，`Not what you've signed up for`
- 原因：最早清晰定义外部环境可劫持 LLM-integrated application 的威胁模型

### 11.2 Agent-specific prompt injection benchmark
- 开创者：`InjecAgent` 作者团队
- 原因：把 IPI 明确推进到 tool-using agents

### 11.3 Dynamic agent security evaluation
- 开创者：`AgentDojo`
- 原因：从静态测试走向动态环境 benchmark

### 11.4 Harmful multi-step task benchmark
- 开创者：`AgentHarm`
- 原因：把“完成坏任务”而不是“生成坏文本”作为主目标

### 11.5 Autonomous cyber agent capability
- 早期开创者：`Out of the Cage`
- milestone 证明者：`Hack Websites`、`Exploit One-day`

### 11.6 General-purpose agent safety benchmark
- milestone：`ToolEmu`
- milestone consolidation：`Agent-SafetyBench`

### 11.7 Guard-agent runtime protection
- 开创者：`GuardAgent`

### 11.8 Privilege-control / least-privilege agents
- milestone：`Prompt Flow Integrity`
- 成熟代表：`Progent`

### 11.9 Diagnostic guardrails
- 开创者：`AgentDoG`

### 11.10 Timing-aware intervention
- 开创者：`StepShield`

### 11.11 Formal specification and formal safety for agents
- 开创者：`Formally Specifying the High-Level Behavior of LLM-Based Agents`
- 重要推进者：`Formal-LLM`

### 11.12 Temporal safety and constrained safe tool use
- 开创 milestone：`Enforcing Temporal Constraints for LLM Agents`

### 11.13 Control protocols for untrusted agents
- 开创者：`AI Control`

### 11.14 Sleeper / hidden-objective / alignment-faking branch
- empirical wake-up call：`Sleeper Agents`
- strategy-visibility milestone：`Alignment faking`

### 11.15 Auditable deployment / trusted execution for agents
- benchmark/audit predecessor：`Attestable Audits`
- agent deployment milestone：`Proof-of-Guardrail`

---

## 12. 如果按“当前学术影响力”粗分层，哪些是第一梯队

这里的“影响力”是综合：

- 引用热度
- 被后续工作当作祖先的频率
- 是否定义了一个独立子领域

### 第一梯队：共同祖先级

- `Not what you've signed up for`
- `ToolEmu`
- `AgentHarm`

这三篇是目前最像“全局祖先”的。

### 第二梯队：分支开创级

- `InjecAgent`
- `AgentDojo`
- `Hack Websites`
- `Exploit One-day`
- `GuardAgent`
- `Agent-SafetyBench`
- `ShieldAgent`
- `AI Control`

这些论文未必全都已经高引，但基本都开出了后续明确分支。

### 第三梯队：新兴但非常关键的 2025-2026 分支奠基者

- `StepShield`
- `AgentDoG`
- `Progent`
- `Enforcing Temporal Constraints`
- `SafeArena`
- `OS-Harm`
- `Proof-of-Guardrail`
- `Alignment faking`

这些论文很多太新，不能只看当前引用数。

---

## 13. 如果要写一篇全面 survey，可以怎么组织

我建议把 agentic safety survey 写成下面 6 大章：

### Chapter 1: Threat Model Shift
- 从 chatbot safety 到 agentic safety
- 为什么工具、环境、长轨迹改变了问题定义
- 核心祖先：`Not what you've signed up for`, `ToolEmu`

### Chapter 2: Attack Surfaces
- indirect prompt injection
- web-agent attacks
- tool/skill supply chain
- 关键论文：`InjecAgent`, `AgentDojo`, `WASP`, `Skill-Inject`, `MalTool`

### Chapter 3: Harm and Misuse
- harmful-task completion
- autonomous cyber capability
- computer-use misuse
- 关键论文：`AgentHarm`, `SafeArena`, `Hack Websites`, `Exploit One-day`, `OS-Harm`

### Chapter 4: Evaluation and Benchmarking
- broad safety benchmarks
- adversarial benchmarks
- timing-aware benchmarks
- 关键论文：`Agent-SafetyBench`, `ASB`, `StepShield`

### Chapter 5: Runtime Defense and Formal Enforcement
- guard agents
- privilege control
- policy compilers
- formal verification
- temporal constraints
- 关键论文：`GuardAgent`, `Progent`, `ShieldAgent`, `Enforcing Temporal Constraints`, `Policy Compiler`

### Chapter 6: Oversight, Deception, and Trustworthy Deployment
- AI control
- scheming / hidden objectives
- auditing
- trusted execution / attestation
- 关键论文：`AI Control`, `Sleeper Agents`, `Alignment faking`, `AuditBench`, `Proof-of-Guardrail`

---

## 14. 我对这个领域当前阶段的判断

如果一定要给你一个“全局判断”，我会这样总结：

### 14.1 目前最成熟的方向

- `indirect prompt injection / web-agent security`
- `harmful-task benchmark`
- `broad agent safety evaluation`

这些方向的特点是：

- threat model 比较清楚
- benchmark 比较成熟
- 社区共识较强

### 14.2 目前最值得长期下注的方向

- `privilege control / least privilege agent design`
- `formal verification / temporal constraints`
- `auditable deployment / trusted execution`

这些方向的特点是：

- 当前引用可能不高
- 但一旦进入生产系统，会非常关键

### 14.3 目前最前沿、但仍在形成中的方向

- `control protocols for untrusted agents`
- `alignment faking / hidden objectives / black-box scheming monitors`
- `computer-use agent safety`

这些方向的特点是：

- 概念上极其重要
- 但 benchmark 和可复现实验范式还在快速生长

---

## 15. 最后给你一个“最小但最强”的 milestone 清单

如果你只想在综述里抓住真正的骨架，我建议至少保留下面这些：

1. [`Not what you've signed up for`](https://arxiv.org/abs/2302.12173)  
   定义了 indirect prompt injection

2. [`ToolEmu`](https://arxiv.org/abs/2309.15817)  
   奠定 broad agent risk evaluation

3. [`InjecAgent`](https://arxiv.org/abs/2403.02691)  
   奠定 agent-specific IPI benchmark

4. [`AgentDojo`](https://arxiv.org/abs/2406.13352)  
   奠定 dynamic agent security benchmark

5. [`AgentHarm`](https://arxiv.org/abs/2410.09024)  
   奠定 harmful-task completion benchmark

6. [`LLM Agents can Autonomously Hack Websites`](https://arxiv.org/abs/2402.06664)  
   证明真实 agentic cyber risk

7. [`LLM Agents can Autonomously Exploit One-day Vulnerabilities`](https://arxiv.org/abs/2404.08144)  
   证明真实漏洞利用能力

8. [`GuardAgent`](https://arxiv.org/abs/2406.09187)  
   奠定 runtime guard-agent 路线

9. [`Agent-SafetyBench`](https://arxiv.org/abs/2412.14470)  
   奠定 broad benchmark consolidation

10. [`ShieldAgent`](https://arxiv.org/abs/2503.22738)  
    奠定 verifiable policy reasoning 路线

11. [`Enforcing Temporal Constraints for LLM Agents`](https://arxiv.org/abs/2512.23738)  
    奠定 temporal safety 路线

12. [`AI Control`](https://arxiv.org/abs/2312.06942)  
    奠定 anti-subversion control protocol 路线

13. [`Sleeper Agents`](https://arxiv.org/abs/2401.05566)  
    奠定 deception-aware oversight 的经验基础

14. [`Alignment faking in large language models`](https://arxiv.org/abs/2412.14093)  
    推动 hidden-objective / scheming 进入主流讨论

15. [`StepShield`](https://arxiv.org/abs/2601.22136)  
    奠定 timing-aware intervention

16. [`Proof-of-Guardrail`](https://arxiv.org/abs/2603.05786)  
    奠定 auditable deployment / trusted guardrail

---

## 16. 结论

如果把 agentic safety 压缩成一句话，它的真正脉络是：

`从“环境会不会偷偷给 agent 下指令”，发展到“agent 会不会替你把危险任务做完”，再发展到“我们如何在运行时限制它、形式化约束它、及时监督它，并且证明这些安全机制真的存在”。`

所以，agentic safety 不是一个单点问题，而是一个逐渐展开的研究版图：

- 最早的主轴是 `prompt injection`
- 最快成熟的主轴是 `benchmarking harmful task completion`
- 最可能决定长期落地成败的主轴是 `privilege control + formal verification + auditable deployment`
- 最前沿、也最值得继续盯的主轴是 `control / scheming / hidden-objective oversight`

如果你愿意，我下一步可以继续帮你做两件更重的工作：

1. 把 `agentic_safety_master_list.md` 直接补全，把这份文档里缺失的重要 papers 一并插进去。
2. 再生成一份 `survey提纲版`，直接写成“Related Work”结构，适合你后续写论文或组会报告。
