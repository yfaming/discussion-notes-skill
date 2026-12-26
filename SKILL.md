---
name: discussion-notes
description: "把与 AI agent 的讨论总结沉淀为项目 discussions/ 笔记。"
version: 1.0.0
author: yfaming
license: MIT
tags: [discussions, notes, decisions, project-memory, documentation]
metadata:
  hermes:
    tags: [discussions, notes, decisions, project-memory, documentation]
created_by: agent
---

# Discussion Notes（讨论笔记）

把和 AI agent 聊出来的东西——结论、依据、踩过的坑——总结成项目里的文件，以后能找到、能引用，不会随着聊天记录沉底。

聊天 thread 只算草稿；**项目目录里的文件才算数**。

## When to Use

- 「记一下这次讨论」「写个讨论笔记」「沉淀到 discussions」「归档一下」
- 新建或整理项目的 `discussions/` 目录、索引 `discussions/README.md`
- 把散落在聊天记录里的结论整理成文件
- 给某次讨论补「落地」指针，或删掉低价值记录
- 审计 `discussions/` 结构（孤儿目录、命名不合规、坏链接）
- 聊天里提到要记下来，但看不出属于哪个项目（先问用户存哪）

## 硬规则

1. **一次讨论 = 一个 `YYYY-MM-DD-slug.md`**，放在项目根 `discussions/`。日期取讨论日或最后修订日；不用 `001/002` 编号（以后会删并合并，缺号难看）；同一天多份靠 slug 区分。
2. **额外脚本/数据放同名目录 `YYYY-MM-DD-slug/`**（目录名就是 `.md` 文件名去掉 `.md`）。目录可以没有，`.md` 必须有且始终是正文。
3. **`.md` 是记录，不是规范**：不要求有结论，有结论也不代表已执行。要长期执行的规则/流程落到 skill 的 `references/`、`scripts/` 或项目 `jobs/`，再在讨论文件里写 `- 落地：<路径>`。
4. **只写结论和关键依据，不复述聊天**。事实口径/机制/参考资料（不是决定）放 skill 的 `references/`，讨论里只留指针。
5. **索引 `discussions/README.md` 必须同步**：表头 `| 日期 | 议题 | 落地 |`，倒序（新在上），链接指向 `YYYY-MM-DD-slug.md`。删/改/重命名讨论后立刻重建索引并检查有没有别处链接到被删文件。
6. **不写空记录**：别处已经写过的内容（项目 README、skill reference）、一次性活动、已停任务的经过，不值得单独成页。写之前先查有没有记过。

## 没有明确项目时

先确认这条笔记该落到哪个项目，**不要默认写进当前目录、home、缓存目录或 skill 目录**：

- 会话的 cwd 本身就是一个项目（有 `.git`，或 `AGENTS.md` / `README.md` 描述了这个目录）→ 直接写到该项目的 `discussions/`。
- 不在任何项目里（比如在 home 目录、或聊天平台里随手聊起来）→ **先问用户一句**：「这次讨论记到哪个项目？」并给候选：本机已有的项目目录里挑 2–3 个与话题相关的，或者「新建一个项目」。
- 用户说不用记、先不记 → 不写文件；可以在回复里简单总结一下。
- 只有用户明确说「这是临时笔记 / 不属于任何项目」时，才单独建一个 notes 目录（如 `~/notes/`），不要默认新建。

## 语言

讨论文件用**讨论时的语言**写（用户说中文就中文，说英文就英文），同一个项目内保持一致。模板给中文，英文对应词：

- `- 日期：` → `- Date:`
- `- 来源：` → `- Source:`
- `- 状态：` → `- Status:`
- `- 落地：` → `- Landed at:`
- 索引表头 `| 日期 | 议题 | 落地 |` → `| Date | Topic | Landed at |`

## 讨论文件模板

```markdown
# <议题一句话>

- 日期：YYYY-MM-DD
- 来源：会话「<标题>」(session_id) / 用户原话
- 状态：生效 / 已决定 / 待决定 / 调研资料
- 落地：`.agents/skills/<skill>/references/<doc>.md`、`jobs/<job>/...` 或「无（未执行 / 待决定 / 已废止）」

## 背景

为什么聊这件事（1–3 句）。

## 结论

- 结论逐条写；数字、口径、反例带上。没有结论就写「倾向 / 未定」。

## 依据 / 备注

证据、数据、引用（长数据放同名目录，正文写文件名）。
```

「状态」和「落地」是给未来的自己和 agent 看的：这条讨论到底有没有变成规则、规则在哪。

## 同名目录放什么

- 只放**值得保留**的脚本/数据：分析结果、数据快照、SQLite/JSON/CSV。
- 不把执行过的所有脚本和原始日志都搬进来；能从公开源重新抓的、几行就能重写的，不存。
- 数据文件在正文里点一次名（`数据：本目录 top-posters.json`），索引的「落地」列写「数据在本目录」。

## 索引格式

`discussions/README.md` 顶部写清约定，下面一张表，倒序：

```markdown
| 日期 | 议题 | 落地 |
|---|---|---|
| 2026-12-25 | [为什么用日期命名](2026-12-25-date-naming.md) | 无（仅记录） |
| 2026-12-20 | [某次分析](2026-12-20-demo-analysis.md) | 数据在本目录 |
```

## 从聊天沉淀（工作流）

1. 找到原始会话（按关键词/日期搜索聊天记录），读完整结论和数字，不凭记忆写。
2. 判断去向：要执行的规则 → skill `references/`/`scripts/` 或项目 `jobs/`；只是事实/调研 → `references/`；有过程的决定 → `discussions/`。
3. 写 `.md`（模板见上）；数据值得留就建同名目录移进去，不要只留在缓存目录。
4. 更新 `discussions/README.md` 索引；`git add -A && git commit`。
5. 跑审计（见下）。

## 审计

`scripts/verify_discussions.py` 检查：

- `discussions/` 下每个目录都有同名 `.md`（孤儿目录）
- 每个讨论文件名符合 `YYYY-MM-DD-slug.md`（`README.md` 除外）
- 索引 `README.md` 里有可识别的表头（中英文都认），链接都指向存在的文件，且每个讨论都被索引到（漏收会报错）
- 每个讨论 `- 落地：`/`- Landed at:` 里反引号括起的路径存在（`无`/`None`/占位符跳过）

用法：

```bash
python3 scripts/verify_discussions.py [项目目录]   # 默认当前目录，读 <项目>/discussions
```

可以放进项目的 `verify.sh` 或 CI 里。

## 常见坑

- 用 `001-xxx.md` 编号 → 删并后缺号难看，统一改成日期命名。
- 把目录当正文（`slug/README.md`）→ `ls discussions/*.md` 会漏掉它，列表不完整；`.md` 放外面，附件目录同名。
- 同名目录名写成 `slug.md/` 或和 `.md` 不一致 → 配对检查失败。
- 讨论里抄一整篇 reference 或整段聊天 → 重复且会过期；只留结论 + 指针。
- 删讨论不重建索引 → 索引里悬空链接。
- 把分析结果只留在缓存目录 → 缓存清理就丢了；值得留的移进同名目录。
- 聊天里提到的旧路径（项目搬迁前的）没改就写进记录。

## 适配现有项目

- 已有编号记录（`001-xxx.md`）：`git mv` 改成 `YYYY-MM-DD-slug.md`，重建索引。
- 已有「目录当正文」（`slug/README.md`）：`git mv discussions/<slug>/README.md discussions/<slug>.md`，目录留下装数据，改索引链接为 `.md`。
- 不必一次全改；新建讨论按本约定即可，旧记录用到时再改。
