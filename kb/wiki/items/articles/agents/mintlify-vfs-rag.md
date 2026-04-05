---
title: "Mintlify: 用虚拟文件系统替代 RAG"
date: 2026-04-04
kind: article
source: hackernews
url: "https://www.mintlify.com/blog/how-we-built-a-virtual-filesystem-for-our-assistant"
primary_topic: agents
topics: ["[[llm]]", "[[agents]]"]
tags: [llm, rag, agent, product]
raw: "[[raw/2026-04-04/summary-mintlify-vfs-rag]]"
---

Mintlify 让 AI Agent 用 grep/cat/ls/find 浏览文档取代 RAG 向量检索。HN 295 points。

## 核心方案

- 把文档组织成虚拟文件系统：每页是文件，每章节是目录
- Agent 用标准文件操作探索文档，而非依赖 top-K 向量检索
- 解决 RAG 的两个短板：跨页面答案 + 精确语法匹配

## 与 AutoWiki 的关联

这正是 Karpathy 描述的 "LLM Knowledge Base" 模式的工业化实践——用文件系统作为 LLM 与知识的接口。AutoWiki 的 kb/ 结构走的是同一条路。

## Related

- [[latentspace-andreessen-browser-death|Latent Space: 浏览器之死]]
