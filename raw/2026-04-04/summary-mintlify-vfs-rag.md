---
title: "Summary: Mintlify — 用虚拟文件系统替代 RAG"
url: https://www.mintlify.com/blog/how-we-built-a-virtual-filesystem-for-our-assistant
source_type: clipped
fetched_at: 2026-04-04T18:00:00+08:00
note: "User-requested deep summary"
---

# Mintlify: 用虚拟文件系统替代 RAG

## TL;DR

Mintlify 构建了 ChromaFs——一个虚拟文件系统，让 AI Agent 用 `grep`/`cat`/`ls`/`find` 探索文档，取代传统 RAG 的 top-K 向量检索。通过将 UNIX 命令翻译为 Chroma 数据库查询，实现了从 46 秒容器启动降至 100 毫秒的 session 创建、零边际计算成本、以及内置的细粒度权限控制。目前服务于每天 3 万+ 对话。

## Key Points

1. **RAG 的两个核心短板**：(a) 跨页面答案——答案分散在多个文档中，top-K 检索只能拿到片段；(b) 精确语法匹配——用户需要准确的 API 签名或代码示例，向量相似度搜不到。

2. **为什么不用真实容器/sandbox**：p90 启动时间 46 秒（用户盯着 loading spinner）。按 85 万次/月对话 × 最小配置估算，年成本 $70K+。

3. **ChromaFs 架构**：
   - 基于 Vercel Labs 的 `just-bash`（TypeScript 实现的 bash），支持 `grep`/`cat`/`ls`/`find`/`cd`
   - 每个 UNIX 命令被翻译为 Chroma 数据库查询
   - 文件树存储为压缩 JSON `__path_tree__`，初始化时解压到内存，`ls`/`cd`/`find` 零网络调用
   - `cat` 从 Chroma 按 `chunk_index` 排序重组完整页面，结果缓存
   - `grep -r` 先用 Chroma `$contains`/`$regex` 做粗筛，再 bulkPrefetch 到 Redis，最后内存精筛

4. **性能对比**：

   | 指标 | Sandbox | ChromaFs |
   |------|---------|----------|
   | P90 启动 | ~46 秒 | ~100 毫秒 |
   | 边际成本 | ~$0.0137/对话 | ~$0 |
   | 搜索机制 | 磁盘线性扫描 | DB 元数据查询 |

5. **权限控制（RBAC）**：文件树构建前按用户 session token 裁剪路径。Agent 看不到也引用不了无权访问的文件。在真实 sandbox 中需要 Linux user groups + chmod，这里只需几行过滤代码。

6. **只读设计**：所有写操作返回 `EROFS` 错误。Agent 自由探索但无法修改文档。无状态，无 session 清理，无交叉污染风险。

## Why This Matters

**对 ohmyfeed 的直接启示**：

ohmyfeed 的 `kb/` 结构（items/topics/sources + `_index.md`）本质上就是一个给 LLM 用的虚拟文件系统。Mintlify 验证了这个模式在工业规模上可行。几个可借鉴的点：

- **索引文件是关键**：Mintlify 用 `__path_tree__` 做全局索引，对应 ohmyfeed 的 `_index.md`。当 kb 规模增长，需要更细粒度的索引。
- **grep 先粗筛再精筛**：ohmyfeed 的 `/kb search` 可以参考这个两阶段策略——先用简单匹配缩小范围，再精读。
- **只读 + 无状态**：ohmyfeed 的 kb/ 对用户是只读的（LLM 维护），这个设计原则与 ChromaFs 一致。

**对 AI Agent 工具链的启示**：

- Agent 不需要真实文件系统，只需要文件系统的 **接口（illusion）**
- `grep`/`cat`/`ls`/`find` 四个命令已经是 Agent 探索知识的充分接口
- 这与 Karpathy 描述的 "LLM Knowledge Base" 模式高度一致：不需要 fancy RAG，文件系统 + LLM 就够了

## Notable Details

- 基于 `just-bash` by Vercel Labs（Malte Ubl）——TypeScript bash 实现，可插拔的 `IFileSystem` 接口
- 大文件（OpenAPI specs）用 lazy file pointer，`ls` 可见但 `cat` 时才真正 fetch
- 每天服务 3 万+ 对话，跨 850K/月用户
- Chroma 数据库同时服务传统搜索和文件系统两个场景，基础设施复用

## Open Questions

- ChromaFs 的 `grep` 对正则表达式的支持深度？Chroma 的 `$regex` 功能较弱
- 当文档规模从几百页增长到数万页时，内存中的文件树是否成为瓶颈？
- 是否可以将这个模式推广到非文档场景——比如代码仓库、知识库？

## Related

- [[hn-mintlify-vfs-rag-2026|KB 条目：Mintlify VFS vs RAG]]
- [[podcast-latentspace-andreessen-2026-04|Latent Space: 浏览器之死]] — Andreessen 的 "Agent 取代浏览器" 论点与此呼应
- [[arxiv-2604.02006|ProCeedRL]] — Agent 推理增强，同属 Agent 工具链研究
- [[arxiv-2604.02029|Memory Forgetting for Agents]] — Agent 记忆管理，互补主题
