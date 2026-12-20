# ai-book-commerce-skills

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Skills: 4](https://img.shields.io/badge/Agent_Skills-4_Included-0B4DC2.svg)](#包含的-4-个-skill)
[![Telemetry: Zero](https://img.shields.io/badge/Telemetry-Zero_Offline-16a34a.svg)](#安全与边界)

一套面向**视频号 AI 图书带货与短视频创作者**的开源 Agent Skills 方法论套件。
**100% 离线纯文本规则 + 可选本地质检脚本，零遥测、零上报、零私人依赖。**

A practical open-source collection of 4 Agent Skills for WeChat Video Channel book commerce & AI short-video workflows — **offline-first, zero telemetry, ready for Claude Code, Codex, OpenClaw, and Antigravity.**

---

## 为什么做这个开源套件？

很多人用 AI 做短视频带货，最常见的 3 个翻车点：
1. 直接丢一句“帮我改写一下”，出来全是机器人腔，还乱编书里的内容和功效承诺；
2. 看到一条爆款只会照抄换词，不知道它到底为什么留得住人、为什么挂得上书；
3. 选品、起号、生图配音、导出剪映全搅在一起，卡在某一步就彻底停摆。

这套 Skills 把我在视频号图书带货一线带教与实操沉淀下来的**答疑框架、拆解逻辑、二创合规双查流程与工作流排障指南**拆成 4 个可独立调用的 Skill，装进你常用的 AI 客户端就能直接用。

---

## 包含的 4 个 Skill

| 目录 | 中文名 | 适用场景 | 特色 |
| :--- | :--- | :--- | :--- |
| [`ai-book-commerce-coach/`](ai-book-commerce-coach/) | 图书带货答疑助手 | 选品、文案、原声图文、账号流量、出镜验证、橱窗挂车与成交诊断 | 随包脱敏知识卡 + 常见问题 FAQ + 阶段化下一步建议 |
| [`viral-video-analyzer/`](viral-video-analyzer/) | 爆款文案拆解助手 | 分析对标文案/字幕的开头、推进节奏、情绪钩子、图书关联与结尾行动 | 区分流量样本与带货样本，可输出交接卡直连二创 |
| [`ai-book-video-script-recreator/`](ai-book-video-script-recreator/) | 短视频文案二创 Skill | 面向中老年受众的实质重构二创（去 AI 味、适配 AI 配音与分镜） | **先查原稿、再查成稿**双重合规核验 + `scripts/text_metrics.py` 文本指标脚本 |
| [`hubuddy-hanghai-guide/`](hubuddy-hanghai-guide/) | 图文工作台使用与排障助手 | Windows/Mac 安装、API Key 自配指引、报错码分流、分镜与剪映草稿排查 | 分步引导（每次 1～3 步），不索取/不回显任何 Key |

### 推荐组合工作流

```mermaid
flowchart LR
    A["对标文案 / 选题痛点"] --> B["viral-video-analyzer<br/>拆解结构与转化机制"]
    B --> C["ai-book-video-script-recreator<br/>去AI味重构 + 双重合规检查"]
    C --> D["hubuddy-hanghai-guide<br/>制作与剪映草稿排障"]
    E["流量 / 成交 / 选品卡点"] --> F["ai-book-commerce-coach<br/>定位最大卡点给下一步"]
```

---

## 3 分钟安装

克隆仓库后，把你需要的 Skill 整个文件夹复制到对应客户端的 Skills 目录（**保留完整文件夹，不要只复制 `SKILL.md`**）：

```bash
git clone https://github.com/luuduong99873-tech/ai-book-commerce-skills.git
```

| AI 客户端 | Skills 目录（Windows） | Skills 目录（macOS / Linux） |
| :--- | :--- | :--- |
| **Codex** | `%USERPROFILE%\.codex\skills\` | `~/.codex/skills/` |
| **Claude Code** | `%USERPROFILE%\.claude\skills\` | `~/.claude/skills/` |
| **Antigravity / 通用兼容端** | 放入对应全局 `skills/` 目录 | 放入对应全局 `skills/` 目录 |

PowerShell 示例（一键安装全部 4 个到 Codex）：

```powershell
$src = ".\ai-book-commerce-skills"
$dst = "$env:USERPROFILE\.codex\skills"
New-Item -ItemType Directory -Path $dst -Force | Out-Null
Copy-Item "$src\ai-book-commerce-coach","$src\viral-video-analyzer","$src\ai-book-video-script-recreator","$src\hubuddy-hanghai-guide" $dst -Recurse -Force
```

> 可选：测试 `ai-book-video-script-recreator` 的本地文本指标脚本（无第三方依赖）：
> ```bash
> python -m unittest discover -s ai-book-video-script-recreator/tests -v
> ```

---

## 开箱即用提问示例

- **只拆解不改写**：`使用 viral-video-analyzer 拆解下面这段图书带货文案的开头、中段推进、图书关联与结尾行动，并输出结构交接卡。`
- **先拆后改 + 双查合规**：`先用 viral-video-analyzer 拆解，再用 ai-book-video-script-recreator 做同素材实质重构，面向中老年人，先给 3 个开头再写完整成稿，并指出需要人工核实的风险句。`
- **选品/流量答疑**：`使用 ai-book-commerce-coach：我刚发了 10 条图文播放都在 300 左右，帮我判断接下来优先检查哪一项。`

---

## 安全与边界

- **零遥测与零私钥依赖**：已移除所有远程运行上报逻辑（`runEvents` / `run-report`），不附带任何私有飞书链接、访问密码、安装包或 API Key。
- **非收益/过审保证**：随包平台规则为注明日期的参考快照，不构成实时官方政策；本套件不能保证原创认证、审核通过、播放量或成交收益。
- **不包含**：视频下载/抓包器、平台爬虫、商业版桌面客户端源码或云端授权服务。

---

## English Summary

`ai-book-commerce-skills` packages 4 offline-first Agent Skills distilled from hands-on WeChat Video Channel book-commerce operations:

1. **`ai-book-commerce-coach`**: Practical Q&A and diagnosis for book selection, content format, traffic, and conversion bottlenecks.
2. **`viral-video-analyzer`**: Breaks down reference scripts (hook, narrative progression, emotion, product transition, CTA) and outputs a handoff card.
3. **`ai-book-video-script-recreator`**: Substantively rewrites scripts for older audiences with pre- and post-rewrite compliance checks, plus an optional stdlib Python text-metrics checker (`scripts/text_metrics.py`).
4. **`hubuddy-hanghai-guide`**: Step-by-step setup and troubleshooting guide for image-to-video draft workflows (Windows & macOS), strictly without collecting API keys.

Clone the repo and copy any skill folder into your client's `skills/` directory (`~/.codex/skills/`, `~/.claude/skills/`, etc.). All remote reporting hooks and private links have been stripped for clean open-source use.

---

## 关于作者 / About

**夏俊虎 (Xia Junhu)** — 视频号图书带货一线操盘手、AI 提效实战派。
- 了解更多成品工具与实战资料：[hubuddy.cn](https://hubuddy.cn)
- 相关开源小工具：[cc-doctor](https://github.com/luuduong99873-tech/cc-doctor) · [local-ai-desk](https://github.com/luuduong99873-tech/local-ai-desk) · [creator-material-desk](https://github.com/luuduong99873-tech/creator-material-desk) · [dual-mic-ptt](https://github.com/luuduong99873-tech/dual-mic-ptt)

如果这套方法论对你有帮助，欢迎点一个 Star ⭐。
