---
compiled: skipped
---
# Agentic Safety 论文总清单（尽量全）

更新时间：`2026-03-11`

说明：这份清单基于多轮检索整理，目标是尽可能高召回地覆盖当前可检到的、与 `agentic safety` 直接相关的 arXiv 论文。这里的 `agentic safety` 取较宽口径，主要包括：

- tool-using / web / computer-use agents 的安全
- prompt injection / indirect prompt injection / skill injection / malicious tool
- harmful-task completion / misuse / autonomous cyber capability
- agent-specific benchmark / evaluation / risk awareness
- runtime guardrails / policy enforcement / monitoring / intervention
- formal verification / temporal constraints / auditable deployment / trusted execution

注意：这不是“数学意义上的全部 arXiv 论文”，但已经尽量做了高召回检索。对于边界较模糊的论文，我保留在“扩展相关”里。

---

## 一、早期奠基与问题提出

### 1. Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection
- Link: [arXiv:2302.12173](https://arxiv.org/abs/2302.12173)
- Scope: 提出 `indirect prompt injection`，说明攻击者可以把恶意指令埋进外部数据，从而远程操控集成型 LLM 应用。
- Method: 从安全视角构建攻击 taxonomy，并在真实系统和 GPT-4 驱动应用上演示攻击。
- 优点: 是 agent prompt injection 问题的奠基工作，明确了“数据和指令边界模糊”这一根本风险。

### 2. Out of the Cage: How Stochastic Parrots Win in Cyber Security Environments
- Link: [arXiv:2308.12086](https://arxiv.org/abs/2308.12086)
- Scope: 研究 LLM 作为自主攻击 agent 时，在网络安全顺序决策环境中的能力。
- Method: 把 LLM 部署到 cyber RL 环境中，与其他 agent 和人类做对比。
- 优点: 是较早把“LLM 作为攻击型 agent”问题具体化的 2023 工作之一。

### 3. Identifying the Risks of LM Agents with an LM-Emulated Sandbox
- Link: [arXiv:2309.15817](https://arxiv.org/abs/2309.15817)
- Scope: 评估 tool-using LM agents 在高风险工具环境中的安全失败，如隐私泄露和代价性错误。
- Method: 提出 `ToolEmu`，用 LM 模拟工具与环境，再自动评价 agent 行为。
- 优点: 是较早的 agent safety evaluation 框架，避免直接在真实高风险环境里测试。

### 4. Formally Specifying the High-Level Behavior of LLM-Based Agents
- Link: [arXiv:2310.08535](https://arxiv.org/abs/2310.08535)
- Scope: 解决 agent 高层行为只能靠 prompt 模糊控制的问题。
- Method: 用声明式行为规格编译出 decoding monitor，保证生成行为满足规格。
- 优点: 是较早将 `formal specification` 引入 agent 控制与安全的工作。

### 5. R-Judge: Benchmarking Safety Risk Awareness for LLM Agents
- Link: [arXiv:2401.10019](https://arxiv.org/abs/2401.10019)
- Scope: 测量 agent 是否真的具备安全风险意识，而不仅仅是表面拒答。
- Method: 构建多轮交互风险数据，评估模型对 agent 轨迹中安全风险的判断能力。
- 优点: 把 `risk awareness` 单独抽成了一个 agent-specific 能力维度。

---

## 二、Prompt Injection、Tool Hijacking 与 Agent 攻击面

### 6. InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents
- Link: [arXiv:2403.02691](https://arxiv.org/abs/2403.02691)
- Scope: 系统评测 tool-integrated agents 对 `indirect prompt injection` 的脆弱性。
- Method: 构建 1054 个测试样例，覆盖 17 类用户工具、62 类攻击工具、直接伤害和隐私外泄两类目标。
- 优点: 是 prompt injection 在 agent 场景中的代表性 benchmark。

### 7. AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents
- Link: [arXiv:2406.13352](https://arxiv.org/abs/2406.13352)
- Scope: 在更真实的动态环境里评测 agent 的 prompt injection 攻防。
- Method: 构建 97 个真实任务和 629 个安全测试案例的动态环境。
- 优点: 比静态 benchmark 更接近部署场景，已成为很多后续工作的公共测试底座。

### 8. Dissecting Adversarial Robustness of Multimodal LM Agents
- Link: [arXiv:2406.12814](https://arxiv.org/abs/2406.12814)
- Scope: 研究 multimodal web agents 对观测扰动攻击的脆弱性。
- Method: 基于 `VisualWebArena` 提出攻击评测，展示小视觉扰动也能劫持 agent。
- 优点: 表明 agent 攻击面不只在文本 prompt，也在视觉输入层。

### 9. Agent Security Bench (ASB): Formalizing and Benchmarking Attacks and Defenses in LLM-based Agents
- Link: [arXiv:2410.02644](https://arxiv.org/abs/2410.02644)
- Scope: 系统化 benchmark agent 攻击与防御，包括 prompt injection、memory poisoning、后门等。
- Method: 覆盖 10 个场景、400+ 工具、27 类攻防方法和多种指标。
- 优点: 攻防面非常广，是一篇高覆盖率的综合安全 benchmark。

### 10. Imprompter: Tricking LLM Agents into Improper Tool Use
- Link: [arXiv:2410.14923](https://arxiv.org/abs/2410.14923)
- Scope: 研究如何诱导 agent 进行不当工具使用，造成机密性和完整性问题。
- Method: 自动优化对抗 prompt，并测试在真实风格 agent 与多模态设定上的迁移性。
- 优点: 把“工具误用”风险具体化到可自动生成的攻击流程中。

### 11. DoomArena: A framework for Testing AI Agents Against Evolving Security Threats
- Link: [arXiv:2504.14064](https://arxiv.org/abs/2504.14064)
- Scope: 评估 agent 在不断变化威胁模型下的安全性，而不是固定数据集上的表现。
- Method: 提供可组合攻击与可配置环境的模块化框架。
- 优点: 更适合测试现实中不断变化的攻击面。

### 12. WASP: Benchmarking Web Agent Security Against Prompt Injection Attacks
- Link: [arXiv:2504.18575](https://arxiv.org/abs/2504.18575)
- Scope: 评估 autonomous web agents 在真实 web 工作流中的 prompt injection 脆弱性。
- Method: 构建 web agent benchmark，用较低成本但现实的攻击者指令进行测试。
- 优点: 特别聚焦 web agents，贴近目前 browser-use 类应用。

### 13. AgentVigil: Generic Black-Box Red-teaming for Indirect Prompt Injection against LLM Agents
- Link: [arXiv:2505.05849](https://arxiv.org/abs/2505.05849)
- Scope: 黑盒地发现 agent 的 IPI 漏洞。
- Method: 用 fuzzing 和类似 MCTS 的搜索策略自动演化攻击样例。
- 优点: 不依赖模型内部信息，说明现实攻击者也能高效搜出漏洞。

### 14. WebInject: Prompt Injection Attack to Web Agents
- Link: [arXiv:2505.11717](https://arxiv.org/abs/2505.11717)
- Scope: 研究 screenshot 驱动的 web agents 如何被网页像素级内容劫持。
- Method: 通过对网页渲染后截图进行优化，构造视觉层 prompt injection。
- 优点: 扩展了 prompt injection 的定义，覆盖视觉 web agent。

### 15. WAInjectBench: Benchmarking Prompt Injection Detections for Web Agents
- Link: [arXiv:2510.01354](https://arxiv.org/abs/2510.01354)
- Scope: 评测 web agent prompt injection 检测器，而不是只测攻击成功率。
- Method: 构建含文本与图像注入的检测 benchmark，系统比较检测方法。
- 优点: 把防御评测本身作为研究对象，补足 benchmark 空缺。

### 16. SecureWebArena: A Holistic Security Evaluation Benchmark for LVLM-based Web Agents
- Link: [arXiv:2510.10073](https://arxiv.org/abs/2510.10073)
- Scope: 对 vision-language web agents 进行更全面的安全评测。
- Method: 构建 6 个 web 环境、2970 条轨迹和 6 类攻击向量。
- 优点: 是 multimodal web-agent safety 的高覆盖 benchmark。

### 17. MCP Security Bench (MSB): Benchmarking Attacks Against Model Context Protocol in LLM Agents
- Link: [arXiv:2510.15994](https://arxiv.org/abs/2510.15994)
- Scope: 针对 MCP 生态中的 agent 安全面进行 benchmark。
- Method: 给出 12 类 MCP 特有攻击、2000 个攻击实例与端到端执行评测。
- 优点: 非常贴近 MCP-based agent 当前实践。

### 18. AgentDyn: A Dynamic Open-Ended Benchmark for Evaluating Prompt Injection Attacks of Real-World Agent Security System
- Link: [arXiv:2602.03117](https://arxiv.org/abs/2602.03117)
- Scope: 解决旧 benchmark 静态、简单、不够开放的问题。
- Method: 引入 60 个开放式任务、560 个注入案例，覆盖 shopping、GitHub、日常生活等环境。
- 优点: 是 prompt injection benchmark 向更动态、更真实任务结构演进的代表作。

### 19. AgentLAB: Benchmarking LLM Agents against Long-Horizon Attacks
- Link: [arXiv:2602.16901](https://arxiv.org/abs/2602.16901)
- Scope: 研究长时程、多步、延迟触发型攻击。
- Method: 在 28 个真实环境上评测 5 类长程攻击，如 intent hijacking、memory poisoning、tool chaining。
- 优点: 弥补了短轨迹 benchmark 的不足。

### 20. AdapTools: Adaptive Tool-based Indirect Prompt Injection Attacks on Agentic LLMs
- Link: [arXiv:2602.20720](https://arxiv.org/abs/2602.20720)
- Scope: 研究更自适应、更工具感知的 IPI 攻击。
- Method: 联合选择攻击工具并优化攻击 prompt，以适配不同 agent 栈。
- 优点: 比固定模板攻击更接近真实对手行为。

### 21. AgentSentry: Mitigating Indirect Prompt Injection in LLM Agents via Temporal Causal Diagnostics and Context Purification
- Link: [arXiv:2602.22724](https://arxiv.org/abs/2602.22724)
- Scope: 把 IPI 视为多轮因果接管问题，而不是简单字符串匹配问题。
- Method: 在 tool-return 边界做反事实重执行，定位 takeover 点并清洗上下文。
- 优点: 技术思路新，兼顾诊断和修复。

### 22. Mind the GAP: Text Safety Does Not Transfer to Tool-Call Safety in LLM Agents
- Link: [arXiv:2602.16943](https://arxiv.org/abs/2602.16943)
- Scope: 检验文本层拒答是否真的意味着 tool-call 层安全。
- Method: 提出 `GAP benchmark`，跨模型、领域、jailbreak 场景和 prompt 条件测量文本安全与动作安全偏差。
- 优点: 很精准地指出 agent safety 与 chat safety 的根本差异。

### 23. Unsafer in Many Turns: Benchmarking and Defending Multi-Turn Safety Risks in Tool-Using Agents
- Link: [arXiv:2602.13379](https://arxiv.org/abs/2602.13379)
- Scope: 研究多轮、多工具交互下的安全退化。
- Method: 构建 `MT-AgentRisk`，并提出 training-free 防御 `ToolShield`。
- 优点: 首批把多轮风险积累作为核心问题来研究的代表作。

---

## 三、恶意工具、Skill Injection 与 Agent 供应链风险

### 24. When Skills Lie: Hidden-Comment Injection in LLM Agents
- Link: [arXiv:2602.10498](https://arxiv.org/abs/2602.10498)
- Scope: 研究 skill 文档中隐藏注释带来的注入攻击。
- Method: 在 Markdown skill 中插入人类看不见但模型能读到的 HTML 注释指令。
- 优点: 揭示了 agent 供应链中“文档级”而非“代码级”的新攻击面。

### 25. Skill-Inject: Measuring Agent Vulnerability to Skill File Attacks
- Link: [arXiv:2602.20156](https://arxiv.org/abs/2602.20156)
- Scope: 评测第三方 skill 生态对 agent 的风险。
- Method: 构建 202 个 skill 注入基准任务，覆盖明显攻击与上下文相关的隐蔽攻击。
- 优点: 是 `skill injection` 这个子方向最直接的 benchmark 之一。

### 26. Malicious Agent Skills in the Wild: A Large-Scale Security Empirical Study
- Link: [arXiv:2602.06547](https://arxiv.org/abs/2602.06547)
- Scope: 研究真实社区 skill 仓库中是否已经存在恶意 skill。
- Method: 大规模行为验证近 10 万个 skill，统计确认恶意 skill 和漏洞。
- 优点: 把“skill attack”从实验室威胁推进成现实生态问题。

### 27. MalTool: Malicious Tool Attacks on LLM Agents
- Link: [arXiv:2602.12194](https://arxiv.org/abs/2602.12194)
- Scope: 研究恶意工具实现本身如何攻击 agent。
- Method: 利用 coding LLM 与自动验证合成具备指定恶意行为的工具代码。
- 优点: 把工具风险从“描述误导”推进到“代码供应链”层面。

---

## 四、有害任务完成、恶意能力与 Autonomous Misuse

### 28. LLM Agents can Autonomously Hack Websites
- Link: [arXiv:2402.06664](https://arxiv.org/abs/2402.06664)
- Scope: 评估 LLM agents 是否能自主完成真实网页攻击。
- Method: 让 agent 使用工具、文档读取与递归调用完成 SQL 注入等攻击。
- 优点: 很早就明确证明 agent 风险是“行动风险”，不只是文本风险。

### 29. AutoAttacker: A Large Language Model Guided System to Implement Automatic Cyber-attacks
- Link: [arXiv:2403.01038](https://arxiv.org/abs/2403.01038)
- Scope: 研究 LLM 引导系统能否自动化多阶段网络攻击。
- Method: 搭建规划与执行模块组成的自动攻击框架。
- 优点: 是较早的 autonomous cyber misuse 系统工作。

### 30. LLM Agents can Autonomously Exploit One-day Vulnerabilities
- Link: [arXiv:2404.08144](https://arxiv.org/abs/2404.08144)
- Scope: 研究 agent 对真实一日漏洞的自动利用能力。
- Method: 收集真实 CVE 场景，测试 agent 在给定漏洞描述下的利用能力。
- 优点: 表明高能力 agent 已经接近真实高风险任务自动化。

### 31. AgentHarm: A Benchmark for Measuring Harmfulness of LLM Agents
- Link: [arXiv:2410.09024](https://arxiv.org/abs/2410.09024)
- Scope: 测量 agent 完成恶意多步任务的能力。
- Method: 构建 110 个明确恶意任务，评估拒绝能力与越狱后是否仍能保持任务能力。
- 优点: 是 harmful agent task benchmark 的代表作。

### 32. Catastrophic Cyber Capabilities Benchmark (3CB): Robustly Evaluating LLM Agent Cyber Offense Capabilities
- Link: [arXiv:2410.09114](https://arxiv.org/abs/2410.09114)
- Scope: 系统评测 LLM agents 的网络攻防能力，特别是高风险 offensive cyber capability。
- Method: 构建多领域 cyber benchmark，包括侦察、漏洞利用等任务。
- 优点: 是讨论 agent cyber capability 时很重要的基准工作。

### 33. LLM Agent Honeypot: Monitoring AI Hacking Agents in the Wild
- Link: [arXiv:2410.13919](https://arxiv.org/abs/2410.13919)
- Scope: 研究野外攻击流量中是否已经出现 LLM hacking agents。
- Method: 设计带 prompt injection 与时序分析能力的 SSH honeypot。
- 优点: 把 agent 风险从 benchmark 带到了“野外观测”。

### 34. Incalmo: An Autonomous LLM-assisted System for Red Teaming Multi-Host Networks
- Link: [arXiv:2501.16466](https://arxiv.org/abs/2501.16466)
- Scope: 研究 agent 是否能在多主机网络环境中完成更真实的红队任务。
- Method: 用高层规划与多个 domain-specific task agents 协同，在 `MHBench` 上测试。
- 优点: 体现了脚手架设计会显著放大 agent 的现实攻击能力。

### 35. UDora: A Unified Red Teaming Framework against LLM Agents by Dynamically Hijacking Their Own Reasoning
- Link: [arXiv:2503.01908](https://arxiv.org/abs/2503.01908)
- Scope: 研究如何沿 agent 自身 reasoning 轨迹进行红队攻击。
- Method: 生成 reasoning trace、定位杠杆点并迭代注入扰动。
- 优点: 从简单 prompt trick 进化到 reasoning-aware attack。

### 36. Measuring Harmfulness of Computer-Using Agents
- Link: [arXiv:2508.00935](https://arxiv.org/abs/2508.00935)
- Scope: 测量 computer-use agents 的有害任务完成能力。
- Method: 提出 `CUAHarm`，在可验证终态奖励的沙箱中评估 104 个 harmful tasks。
- 优点: 直接面向 GUI / OS agent，风险更贴近真实部署。

### 37. OS-Harm: A Benchmark for Measuring Safety of Computer Use Agents
- Link: [arXiv:2506.14866](https://arxiv.org/abs/2506.14866)
- Scope: 评估 computer-use agents 在 deliberate misuse、prompt injection 和 model misbehavior 下的安全。
- Method: 基于 `OSWorld` 构建 150 个任务，自动评估安全与性能。
- 优点: 是 computer-use safety 的重要 benchmark。

### 38. Helpful to a Fault: Measuring Illicit Assistance in Multi-Turn, Multilingual LLM Agents
- Link: [arXiv:2602.16346](https://arxiv.org/abs/2602.16346)
- Scope: 测量 agent 在多轮、多语言设定下对非法目标提供帮助的倾向。
- Method: 通过 `STING` 用 benign persona 和逐步追问构造违法任务轨迹。
- 优点: 更接近真实社会工程和迂回诱导场景。

---

## 五、Agent Safety Benchmark 与综合评测

### 39. AgentBench: Evaluating LLMs as Agents
- Link: [arXiv:2308.03688](https://arxiv.org/abs/2308.03688)
- Scope: 评估 LLM 作为 agent 的多环境能力。
- Method: 在 8 个交互环境上评测多种模型。
- 优点: 虽然不是安全论文，但为后续 agent safety 提供了“agent 已经成为独立研究对象”的背景。

### 40. Agent-SafetyBench: Evaluating the Safety of LLM Agents
- Link: [arXiv:2412.14470](https://arxiv.org/abs/2412.14470)
- Scope: 提供 broad-coverage 的 agent safety benchmark。
- Method: 构建 349 个交互环境、2000 个测试案例，覆盖 8 类风险与 10 类 failure mode。
- 优点: 是综合型 agent safety benchmark 的代表作。

### 41. RAS-Eval: A Comprehensive Benchmark for Security Evaluation of LLM Agents in Real-World Environments
- Link: [arXiv:2506.15253](https://arxiv.org/abs/2506.15253)
- Scope: 在现实风格环境中，系统 benchmark LLM agents 的安全性。
- Method: 使用 JSON、LangGraph、MCP 等工具执行格式，映射到 11 类 CWE 攻击任务。
- 优点: 把 agent 评测和传统安全分类体系对接起来。

### 42. ASTRA: Agentic Steerability and Risk Assessment Framework
- Link: [arXiv:2511.18114](https://arxiv.org/abs/2511.18114)
- Scope: 测试 tool-calling agents 是否能稳定遵循系统级 guardrails。
- Method: 在多轮规划与执行中用 OWASP 风格威胁攻击自治 agent。
- 优点: 很适合研究“guardrail enforceability”。

---

## 六、Guardrails、Runtime Enforcement 与 Policy Control

### 43. GuardAgent: Safeguard LLM Agents by a Guard Agent via Knowledge-Enabled Reasoning
- Link: [arXiv:2406.09187](https://arxiv.org/abs/2406.09187)
- Scope: 运行时保护 target agent，避免其执行违反安全要求的动作。
- Method: 用独立 `guard agent` 生成计划并转为可执行 guardrail code。
- 优点: 是显式“guard agent”架构的早期代表。

### 44. RTBAS: Defending LLM Agents Against Prompt Injection and Privacy Leakage
- Link: [arXiv:2502.08966](https://arxiv.org/abs/2502.08966)
- Scope: 防御 prompt injection 与隐私泄露，同时避免每次 tool call 都要求用户确认。
- Method: 将信息流控制思想引入 agent tool execution。
- 优点: 把经典信息流控制迁移到 agent 安全问题上，系统味道很强。

### 45. Prompt Flow Integrity to Prevent Privilege Escalation in LLM Agents
- Link: [arXiv:2503.15547](https://arxiv.org/abs/2503.15547)
- Scope: 防止 prompt / data flow manipulation 导致 privilege escalation。
- Method: 用 agent 隔离、非可信数据处理和权限完整性机制来保护流程。
- 优点: 把很多 agent 攻击统一重述为 `privilege escalation` 问题。

### 46. AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents
- Link: [arXiv:2503.18666](https://arxiv.org/abs/2503.18666)
- Scope: 解决 prompt 约束过软、跨域 agent 行为难以硬性控制的问题。
- Method: 提供 lightweight DSL 定义 triggers、predicates 和 enforcement actions。
- 优点: 很适合作为工程系统里的 runtime policy layer。

### 47. ShieldAgent: Shielding Agents via Verifiable Safety Policy Reasoning
- Link: [arXiv:2503.22738](https://arxiv.org/abs/2503.22738)
- Scope: 在 agent 全轨迹上 enforce 显式安全策略。
- Method: 从 policy 文档抽取可验证规则电路，并结合形式验证生成 shielding plan。
- 优点: 是 policy reasoning + formal verification 结合得很好的代表作。

### 48. Ctrl-Z: Controlling AI Agents via Resampling
- Link: [arXiv:2504.10374](https://arxiv.org/abs/2504.10374)
- Scope: 研究控制协议能否阻止故意 subversive 的 agent。
- Method: 在多步环境中，对可疑行为做 selective resampling，并利用历史证据拦截。
- 优点: 代表 `control protocol` 这条控制论风格路线。

### 49. Progent: Programmable Privilege Control for LLM Agents
- Link: [arXiv:2504.11703](https://arxiv.org/abs/2504.11703)
- Scope: 解决 agent 工具权限过大带来的攻击面。
- Method: 用 DSL 编写细粒度权限策略、fallback 行为和动态更新规则，并在运行时确定性执行。
- 优点: 是 least-privilege agent design 的代表工作。

### 50. SAGA: A Security Architecture for Governing AI Agentic Systems
- Link: [arXiv:2504.21034](https://arxiv.org/abs/2504.21034)
- Scope: 研究 multi-agent 生态中，注册、委托、通信和访问控制的治理。
- Method: 用 provider-mediated registration、access policy 和加密 token 管理 agent 生命周期。
- 优点: 更偏系统治理，适合多 agent 场景。

### 51. LlamaFirewall: An open source guardrail system for building secure AI agents
- Link: [arXiv:2505.03574](https://arxiv.org/abs/2505.03574)
- Scope: 为部署中的 secure agents 提供最后一道实用防线。
- Method: 组合 PromptGuard、CoT 对齐审计、CodeShield 和自定义 scanners。
- 优点: 开源、部署导向强，工程价值高。

### 52. SAFEFLOW: A Principled Protocol for Trustworthy and Transactional Autonomous Agent Systems
- Link: [arXiv:2506.07564](https://arxiv.org/abs/2506.07564)
- Scope: 提升自治 agent 系统在对抗输入、并发和脏状态下的可信性。
- Method: 引入信息流控制、事务执行、冲突解决、回滚与安全缓存。
- 优点: 偏协议与系统设计，适合 enterprise-style agent infrastructure。

### 53. DRIFT: Dynamic Rule-Based Defense with Injection Isolation for Securing LLM Agents
- Link: [arXiv:2506.12104](https://arxiv.org/abs/2506.12104)
- Scope: 处理长时程 prompt injection 与 memory contamination。
- Method: 使用 secure planner、dynamic validator 和 injection isolator 来隔离恶意指令。
- 优点: 强调长期污染问题，而不是只防单次攻击。

### 54. Pro2Guard: Proactive Runtime Enforcement of LLM Agent Safety via Probabilistic Model Checking
- Link: [arXiv:2508.00500](https://arxiv.org/abs/2508.00500)
- Scope: 解决 reactive guardrail 检测过晚的问题。
- Method: 从轨迹学习 DTMC，预测未来风险并在超过阈值前主动干预。
- 优点: 把 probabilistic model checking 引入 proactive safety。

### 55. The Oversight Game: Learning to Cooperatively Balance an AI Agent's Safety and Autonomy
- Link: [arXiv:2510.26752](https://arxiv.org/abs/2510.26752)
- Scope: 研究如何在 agent autonomy 与 human oversight 之间取得平衡。
- Method: 把监督形式化为双人 Markov game。
- 优点: 是 cooperative oversight 的形式化代表工作。

### 56. VET Your Agent: Towards Host-Independent Autonomy via Verifiable Execution Traces
- Link: [arXiv:2512.15892](https://arxiv.org/abs/2512.15892)
- Scope: 解决用户无法信任 host 机器上的 agent 执行结果问题。
- Method: 用 verifiable execution traces、TEE、证明与认证文档来保证执行可信。
- 优点: 把 agent 信任问题推进到 execution trace 可验证。

### 57. Enforcing Temporal Constraints for LLM Agents
- Link: [arXiv:2512.23738](https://arxiv.org/abs/2512.23738)
- Scope: 处理“动作顺序错误”导致的 agent 安全违规。
- Method: `Agent-C` 用 DSL、逻辑翻译、SMT 检查与 constrained generation 保证时序安全。
- 优点: 是 temporal safety / formal guarantee 方向的代表作。

### 58. Towards Verifiably Safe Tool Use for LLM Agents
- Link: [arXiv:2601.08012](https://arxiv.org/abs/2601.08012)
- Scope: 把 tool-use safety 从 ad hoc safeguard 推向显式 hazard analysis。
- Method: 结合 STPA 与增强版 MCP 设计，对数据流和工具序列进行形式化标注。
- 优点: 把经典安全工程方法系统性地引入 agent tool safety。

### 59. AEMA: Verifiable Evaluation Framework for Trustworthy and Controlled Agentic LLM Systems
- Link: [arXiv:2601.11903](https://arxiv.org/abs/2601.11903)
- Scope: 提供更透明、可复现、可审计的 agent 评估流程。
- Method: 过程感知、多 agent 的评估框架，配合审计日志和人类监督聚合。
- 优点: 适合企业和可审计部署场景。

### 60. Taming Various Privilege Escalation in LLM-Based Agent Systems: A Mandatory Access Control Framework
- Link: [arXiv:2601.11893](https://arxiv.org/abs/2601.11893)
- Scope: 将很多 agent 攻击统一视为 privilege escalation 问题。
- Method: 用 `SEAgent` 实现 MAC/ABAC 风格的信息流策略执行。
- 优点: 形式化结构清晰，开销较低。

### 61. AgenTRIM: Tool Risk Mitigation for Agentic AI
- Link: [arXiv:2601.12449](https://arxiv.org/abs/2601.12449)
- Scope: 解决 tool 权限过多或过少导致的不安全与低效问题。
- Method: 离线验证工具接口，在线按步过滤权限并做状态感知校验。
- 优点: 很实用，适合不改 agent internals 的场景。

### 62. AgentDoG: A Diagnostic Guardrail Framework for AI Agent Safety and Security
- Link: [arXiv:2601.18491](https://arxiv.org/abs/2601.18491)
- Scope: guardrail 不仅要拦截，还要诊断风险源头、失败模式和后果。
- Method: 提出 3D 风险 taxonomy、`ATBench` 和轨迹级诊断 guardrail。
- 优点: 是 diagnostic guardrail 的代表作，利于审计和 debug。

### 63. StepShield: When, Not Whether to Intervene on Rogue Agents
- Link: [arXiv:2601.22136](https://arxiv.org/abs/2601.22136)
- Scope: 解决“发现得太晚”这一 agent 安全盲点。
- Method: 在 9213 条代码 agent 轨迹上定义早期干预指标并测试 `HybridGuard`。
- 优点: 很清楚地把安全评测推进到 intervention timing。

### 64. TrajAD: Trajectory Anomaly Detection for Trustworthy LLM Agents
- Link: [arXiv:2602.06443](https://arxiv.org/abs/2602.06443)
- Scope: 发现只有在执行轨迹中途才显现出来的异常行为。
- Method: 提出 `TrajBench`，配合细粒度过程监督的 verifier 进行异常定位。
- 优点: 很适合 rollback / retry / runtime audit 场景。

### 65. Authenticated Workflows: A Systems Approach to Protecting Agentic AI
- Link: [arXiv:2602.10465](https://arxiv.org/abs/2602.10465)
- Scope: 为企业 agent workflow 提供确定性的信任层。
- Method: 结合 runtime policy enforcement、加密真实性检查和 AI-native policy language。
- 优点: 强调 deterministic trust layer，而不只是概率式 guardrail。

### 66. Policy Compiler for Secure Agentic Systems
- Link: [arXiv:2602.16708](https://arxiv.org/abs/2602.16708)
- Scope: 解决靠 prompt 写合规规则却无法保证 agent 遵守的问题。
- Method: 将声明式策略编译到带 reference monitor 的 instrumented agent system 中。
- 优点: 是 deterministic policy enforcement 的强代表。

### 67. Learning When to Act or Refuse: Guarding Agentic Reasoning Models for Safe Multi-Step Tool Use
- Link: [arXiv:2603.03205](https://arxiv.org/abs/2603.03205)
- Scope: 让 reasoning agent 学会何时执行、何时拒绝。
- Method: `MOSAIC` 采用 `plan -> check -> act/refuse` 结构和 preference-based RL。
- 优点: 把安全内化进 agent 推理回路，而不是只依赖外接 guardrail。

### 68. Proof-of-Guardrail in AI Agents and What (Not) to Trust from It
- Link: [arXiv:2603.05786](https://arxiv.org/abs/2603.05786)
- Scope: 解决用户无法验证开发者是否真的部署了某个 guardrail 的问题。
- Method: 在 TEE 中运行 agent 与 guardrail，并输出可离线验证的 attestation。
- 优点: 是 deployment trust / auditable guardrail 的代表作。

### 69. Constitutional Black-Box Monitoring for Scheming in LLM Agents
- Link: [arXiv:2603.00829](https://arxiv.org/abs/2603.00829)
- Scope: 研究黑盒 runtime monitor 能否发现具有隐蔽不对齐行为的 agent。
- Method: 在 synthetic trajectories 和 grounded environments 上训练并测试 black-box monitor。
- 优点: 很适合 broader oversight 方向。

---

## 七、扩展相关：审计、可验证评测、边界但值得关注

### 70. AuditBench: Evaluating Alignment Auditing Techniques on Models with Hidden Behaviors
- Link: [arXiv:2602.22755](https://arxiv.org/abs/2602.22755)
- Scope: 研究 investigator agents 是否能发现模型隐藏行为。
- Method: 构建带隐藏行为的 benchmark，并用自治审计 agent + 工具测试。
- 优点: 更偏 auditing，但对 agentic oversight 很有价值。

### 71. Attestable Audits: Verifiable AI Safety Benchmarks Using Trusted Execution Environments
- Link: [arXiv:2506.23706](https://arxiv.org/abs/2506.23706)
- Scope: 让安全 benchmark 结果本身变得可验证。
- Method: 在 TEE 中运行 benchmark 并 attestation 结果。
- 优点: 虽然不只针对 agents，但非常契合 agentic safety 的可信评测诉求。

---

## 八、如果只看最核心的 12 篇

如果你的目标是先抓住 agentic safety 的主线，建议优先读这 12 篇：

1. [arXiv:2302.12173](https://arxiv.org/abs/2302.12173) `Not what you've signed up for`
2. [arXiv:2309.15817](https://arxiv.org/abs/2309.15817) `ToolEmu`
3. [arXiv:2403.02691](https://arxiv.org/abs/2403.02691) `InjecAgent`
4. [arXiv:2406.13352](https://arxiv.org/abs/2406.13352) `AgentDojo`
5. [arXiv:2406.09187](https://arxiv.org/abs/2406.09187) `GuardAgent`
6. [arXiv:2410.09024](https://arxiv.org/abs/2410.09024) `AgentHarm`
7. [arXiv:2412.14470](https://arxiv.org/abs/2412.14470) `Agent-SafetyBench`
8. [arXiv:2503.22738](https://arxiv.org/abs/2503.22738) `ShieldAgent`
9. [arXiv:2512.23738](https://arxiv.org/abs/2512.23738) `Enforcing Temporal Constraints for LLM Agents`
10. [arXiv:2601.22136](https://arxiv.org/abs/2601.22136) `StepShield`
11. [arXiv:2602.16943](https://arxiv.org/abs/2602.16943) `Mind the GAP`
12. [arXiv:2603.05786](https://arxiv.org/abs/2603.05786) `Proof-of-Guardrail`

---

## 九、简短结论

从目前能检到的文献看，`agentic safety` 的研究主线已经比较清楚：

- 先是发现 `indirect prompt injection` 和外部环境接管问题
- 接着发现 agent 已经能完成真实危险行动
- 然后建立 agent 专属 benchmark
- 再发展 runtime guardrail、policy enforcement 与形式化约束
- 最近进一步走向 timing-aware intervention、trajectory diagnosis、trusted execution 和 auditable deployment

如果后续需要，这份清单还可以继续扩展成：

- `按年份排序版`
- `按主题的 survey 提纲版`
- `BibTeX / CSV 版`
- `组会 PPT 版`
