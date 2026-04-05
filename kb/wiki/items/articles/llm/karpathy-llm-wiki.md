---
title: "Karpathy: LLM Wiki — 用 LLM 增量编译个人知识库的模式"
date: 2026-04-05
kind: article
source: hackernews
url: "https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f"
primary_topic: llm
topics: ["[[llm]]", "[[agents]]"]
tags: [knowledge-base, wiki, obsidian, RAG-alternative, LLM-tooling, karpathy]
raw: "[[raw/2026-04-05/gist.github.com-karpathy-442a6bf555914893e9891c11519de94f]]"
---

# Karpathy: LLM Wiki — 用 LLM 增量编译个人知识库

Andrej Karpathy 发布的"idea file"，提出用 LLM 增量编译 wiki 替代传统 RAG 的模式。HN 220 points，社区广泛讨论。

## 核心理念

传统 RAG 每次查询从头发现知识，没有积累。LLM Wiki 的区别：**LLM 增量构建和维护一个持久 wiki**——结构化、交叉链接的 markdown 文件集合。知识被编译一次并持续更新，而非每次查询重新推导。

## 三层架构

1. **Raw sources**：不可变的源文档（文章、论文、图片、数据）
2. **Wiki**：LLM 生成并维护的 markdown 文件目录（摘要、实体页、概念页、对比、综合）
3. **Schema**：告诉 LLM wiki 结构和约定的配置文件（如 CLAUDE.md）

## 核心工作流

- **Ingest**: 新源 → LLM 读取 → 写摘要 → 更新索引 → 更新跨页交叉引用。单个源可能触及 10-15 个 wiki 页面
- **Query**: 查询 → LLM 搜索 wiki → 综合回答。好的回答可以归档回 wiki
- **Lint**: 定期健康检查——查找矛盾、过时声明、孤立页面、缺失交叉引用

## 关键洞察

> 知识库维护的瓶颈不是阅读或思考——是簿记。更新交叉引用、保持摘要最新、标注新数据与旧结论的矛盾、维护页面间一致性。人类因维护负担增长快于价值而放弃 wiki。LLM 不厌倦，不忘记更新交叉引用，一次可以触及 15 个文件。

## AutoWiki 的对照

**AutoWiki 正是这个模式的实现**。对照 Karpathy 的描述：
- raw/ = Raw sources ✓
- kb/wiki/ = The Wiki ✓
- CLAUDE.md = The Schema ✓
- `/kb compile` = Ingest ✓
- `/kb lint` = Lint ✓
- Obsidian = IDE ✓

Karpathy 额外提到的可探索方向：合成数据 + 微调让 LLM 把知识存入权重而非 context window。

## Related

- [[mintlify-vfs-rag]] — 文件系统替代 RAG 的工业实践，与 LLM Wiki 理念呼应
- [[latent-space-survey]] — 从潜在空间角度理解 LLM 的知识表征
