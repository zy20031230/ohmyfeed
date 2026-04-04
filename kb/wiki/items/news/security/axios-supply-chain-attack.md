---
title: axios NPM 供应链攻击事后报告
date: 2026-04-04
kind: news
source: hackernews
url: "https://github.com/axios/axios/issues/10636"
primary_topic: security
topics: ["[[open-source]]"]
tags: [security, supply-chain, npm, open-source]
raw: "[[raw/2026-04-04/github.com-axios-axios-issues-10636]]"
---

2026-03-31，axios 维护者账户被盗，两个恶意版本（1.14.1、0.30.4）被发布到 npm，注入 RAT 木马。

## 关键事实

- 恶意依赖 `plain-crypto-js@4.2.1` 安装远程访问木马（macOS/Windows/Linux）
- 恶意版本存活约 3 小时后被发现并撤回
- axios 是最流行的 HTTP 库之一，每周下载量数千万

## 启示

- 单个维护者账户被盗可影响整个 npm 生态
- 企业应启用 lockfile 审计、依赖版本锁定、npm 2FA 强制
- HN 社区（246 points）热议开源安全的系统性脆弱

## Related

- [[openclaw-cve-2026-33579|OpenClaw CVE-2026-33579]]
