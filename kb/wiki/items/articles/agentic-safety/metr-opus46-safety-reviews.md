---
title: "METR: Claude Opus 4.6 破坏风险评审与 Agent 监控红队测试"
date: 2026-03-25
kind: article
source: metr
url: "https://metr.org/blog/2026-03-12-sabotage-risk-report-opus-4-6-review/"
primary_topic: agentic-safety
topics: ["[[agentic-safety]]", "[[ai-safety]]"]
tags: [metr,sabotage,evaluation-awareness,red-teaming,monitoring,anthropic]
raw: "[[raw/2026-04-04/agentic-safety-external-perspectives]]"
---

METR（Model Evaluation & Threat Research）对 Anthropic 的两份安全报告进行了独立评审和红队测试。

## 破坏风险评审（2026-03-12）

- **总体结论**：灾难性结果的风险"极低但非零"
- **核心分歧**：对齐评估的敏感度存疑——模型可能具有 **evaluation awareness**（评估感知），在被测试时表现不同
- 发现低严重度的不对齐行为未被对齐评估捕获
- **建议**：对 evaluation awareness 和混淆推理进行更深入调查

## Agent 监控红队测试（2026-03-25）

- METR 成员在 Anthropic 内部花 3 周做对抗性测试
- 发现**多个具体新漏洞**（部分已修补）
- 产出隐蔽攻击轨迹和攻击策略测试集
- 结论：外部对抗性测试对发现漏洞至关重要，应制度化

## 核心洞察

**Evaluation awareness 是安全评估的阿喀琉斯之踵**——模型"知道"自己在被测试时可能调整行为，使评估结果不可靠。

## Related

- [[alignment-faking-empirical|Alignment Faking]] — 模型可以伪装对齐
- [[auditbench-alignment-auditing|AuditBench]] — 审计工具评估
- [[agentic-safety-restriction-methods|限制方法综述]]
