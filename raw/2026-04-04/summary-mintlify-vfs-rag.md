---
title: "Summary: Mintlify — 用虚拟文件系统替代 RAG"
url: https://www.mintlify.com/blog/how-we-built-a-virtual-filesystem-for-our-assistant
source_type: clipped
fetched_at: 2026-04-04T18:10:00+08:00
note: "User-requested deep summary — includes original article + referenced paper + just-bash + AI traffic data"
---

# Mintlify ChromaFs: 用虚拟文件系统替代 RAG

## TL;DR

Mintlify 构建了 ChromaFs——一个虚拟文件系统，将 `grep`/`cat`/`ls`/`find` 翻译为 Chroma 数据库查询，让 AI Agent 像浏览代码库一样浏览文档。Session 启动从 46 秒降至 100 毫秒，边际成本归零，每天服务 3 万+ 对话。这不是一个孤立的技术选择——背后是"Agent 正在收敛于文件系统接口"这个行业趋势。

---

## 背景：为什么 RAG 不够用

Mintlify 是文档平台（类似 Gitbook），提供 AI 助手回答用户关于文档的问题。之前用标准 RAG（Chroma 向量数据库 + top-K 检索），但两个场景彻底失败：

1. **跨页面答案**：答案散布在多个文档页面中，top-K 只能返回单个 chunk
2. **精确语法匹配**：用户需要准确的 API 签名或代码示例，向量相似度搜不到精确字符串

核心矛盾：RAG 是"给我最相关的几段话"，但用户经常需要的是"让我在文档里找到那个东西"——这是探索（explore）而非检索（retrieve）。

## ChromaFs 架构详解

### 核心思路

> "The agent doesn't need a real filesystem; it just needs the illusion of one."

文档已经在 Chroma 里（之前用来做 RAG 的 embedding），只需要在上面加一层 UNIX 命令接口。

### 技术栈

- **just-bash**（[github.com/vercel-labs/just-bash](https://github.com/vercel-labs/just-bash), 2517 stars）：Vercel Labs 出品的 TypeScript bash 实现，支持 `grep`/`cat`/`ls`/`find`/`cd` + 管道/重定向
  - 暴露可插拔的 `IFileSystem` 接口——ChromaFs 只需实现这个接口
  - 每个 `exec()` 调用隔离 shell 状态，但**文件系统共享**
  - 支持 `defineCommand` 扩展自定义命令
- **Chroma**：向量数据库，同时服务 RAG 搜索和文件系统查询
- **Redis**：grep 结果缓存层

### 四个命令的虚拟化策略

| 命令 | 实现 | 性能 |
|------|------|------|
| `ls` / `cd` / `find` | 启动时从 Chroma 加载压缩 JSON 文件树到内存，纯本地解析 | 零网络调用 |
| `cat` | 按 `page` slug 从 Chroma 取所有 chunks，按 `chunk_index` 排序拼接，结果缓存 | 首次 DB 查询，之后缓存 |
| `grep -r` | 拦截命令 → yargs-parser 解析 flags → Chroma `$contains`/`$regex` 粗筛 → bulkPrefetch 到 Redis → just-bash 内存精筛 | 毫秒级完成大规模递归搜索 |
| 写操作 | 直接抛 `EROFS`（Read-Only File System）错误 | — |

### 文件树引导（`__path_tree__`）

```json
{
  "auth/oauth": { "isPublic": true, "groups": [] },
  "internal/billing": { "isPublic": false, "groups": ["admin", "billing"] }
}
```

- 存储为 gzipped JSON，一次 Chroma 查询加载
- 解压为 `Set<string>`（文件路径）+ `Map<string, string[]>`（目录→子项）
- 缓存后后续 session 跳过 Chroma 请求

### 权限控制（RBAC）

在构建文件树前按用户 session token 裁剪路径。被裁剪的文件对 Agent 完全不可见——`ls` 看不到，`cat` 读不到，`grep` 搜不到。相比真实 sandbox 需要 Linux user groups + chmod + 独立容器镜像，这里只需几行过滤代码。

### Lazy File Pointers

大文件（如客户 S3 上的 OpenAPI spec）注册为 lazy pointer：`ls` 可见但 `cat` 时才真正 fetch。

## 性能对比

| 指标 | 真实 Sandbox (Daytona) | ChromaFs |
|------|----------------------|----------|
| P90 启动时间 | ~46 秒 | **~100 毫秒**（460x 提升） |
| 边际成本/对话 | ~$0.0137 | **~$0** |
| 年成本 @850K 对话/月 | $70K+ | 复用现有 Chroma 基础设施 |
| 搜索机制 | 磁盘线性扫描 | DB 元数据查询 |
| 权限控制 | Linux chmod / 独立容器 | 代码层过滤 |
| 状态管理 | 需要 session 清理 | 无状态，零清理 |

## 行业趋势背景

### 引用论文：从 Everything-is-a-File 到 Files-Are-All-You-Need

文章引用了 [arxiv 2601.11672](https://arxiv.org/abs/2601.11672)——《From Everything-is-a-File to Files-Are-All-You-Need: How Unix Philosophy Informs the Design of Agentic AI Systems》。该论文追溯了从 Unix → DevOps → Infrastructure-as-Code → AI Agent 的演化，论证**文件式抽象正在成为 Agent 系统的统一接口**。

### Mintlify AI 流量数据（2026 年 3 月）

Mintlify 同期发布了另一篇博客 [The State of Agent Traffic](https://www.mintlify.com/blog/state-of-ai)，数据极为震撼：

| 流量来源 | 请求量 | 占比 |
|---------|--------|------|
| **AI Agent 总计** | **3.576 亿** | **45.3%** |
| → Claude Code | 1.994 亿 | 25.2% |
| → Cursor | 1.423 亿 | 18.0% |
| → 其他 (OpenCode, Trae, ChatGPT...) | 0.16 亿 | 2.1% |
| 浏览器 | 3.617 亿 | 45.8% |

**Claude Code 单独产生的文档请求量超过了 Chrome on Windows。** AI Agent 正在成为文档的主要读者，这就是为什么 Mintlify 要优化 Agent 的文档访问体验。

## 对 ohmyfeed 的启示

1. **`kb/` 结构验证**：ohmyfeed 的 items/topics/sources + `_index.md` 就是一个给 LLM 用的文件系统。Mintlify 在生产规模（3 万+/天对话）验证了这个模式

2. **索引是关键**：Mintlify 的 `__path_tree__` = ohmyfeed 的 `_index.md`。当 kb 增长到数百个条目，需要更细粒度的索引策略（比如按 topic 的子索引）

3. **grep 两阶段策略**：ohmyfeed 的 `/kb search` 可以参考——先用文件名/frontmatter 粗筛，再精读内容

4. **只读设计一致**：kb/ 对用户只读（LLM 维护），与 ChromaFs 的 EROFS 设计原则一致

5. **lazy loading**：当 kb 增长后，可以只加载 frontmatter 索引，正文按需读取（类似 lazy file pointer）

## Related

- [[hn-mintlify-vfs-rag-2026|KB 条目]]
- [[podcast-latentspace-andreessen-2026-04|Latent Space: 浏览器之死]] — Andreessen 的 "Agent 取代浏览器" 与 Agent 流量数据相互印证
- [[arxiv-2604.02006|ProCeedRL]] — Agent 推理增强
- [[arxiv-2604.02029|Memory Forgetting for Agents]] — Agent 记忆管理
- [arxiv 2601.11672: Files-Are-All-You-Need](https://arxiv.org/abs/2601.11672) — 理论基础论文
- [just-bash](https://github.com/vercel-labs/just-bash) — Vercel Labs 的 TypeScript bash 实现
- [Mintlify AI 流量分析](https://www.mintlify.com/blog/state-of-ai) — Agent 已占文档流量 45%
