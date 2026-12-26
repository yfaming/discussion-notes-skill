# discussion-notes（讨论笔记）

> An agent skill for recording discussions with AI agents as dated Markdown notes inside a project — one note per topic, optional same-name folder for data/scripts, an index table, and a tiny consistency checker.

把与 AI agent 聊出来的东西（结论、依据、踩过的坑）总结成项目里的文件，而不是散落在聊天记录里。这是给 AI coding agent（Claude Code、Codex CLI、Hermes 等）用的 skill，约定本身对人类也简单。

## 为什么

聊天记录会沉底、会丢、会重复讨论同一件事。讨论笔记把「聊过什么、当时怎么定的、依据是什么、有没有变成规则」落到项目目录里：

- **一次讨论一个 `YYYY-MM-DD-slug.md`**，按日期命名，不用 001/002 编号（删并之后不缺号）。
- **记录不是规范**：不要求有结论，有结论也不一定执行；真正要执行的规则落到 skill 的 `references/`、`scripts/` 或 `jobs/`，讨论里用 `- 落地：` 指针连过去。
- **附件放同名目录**：`2026-12-25-slug.md` 的数据/脚本放 `2026-12-25-slug/`；目录可以没有，`.md` 必须有。
- **索引 `discussions/README.md`**：`| 日期 | 议题 | 落地 |` 一张表，倒序。
- **语言跟随讨论**：中文项目用 `日期/来源/状态/落地`，英文项目用 `Date/Source/Status/Landed at`，脚本两种表头都认。

## 安装

仓库根目录就是 skill（`SKILL.md`）。

- **Hermes**：把本目录（或其中的 `SKILL.md` 所在目录）放到 `~/.hermes/skills/<category>/discussion-notes/`，或用 `skills.external_dirs` 指向它。
- **Claude Code / Codex CLI**：放到 `~/.claude/skills/discussion-notes/` 或项目的 `.agents/skills/discussion-notes/`。
- 或者直接告诉你的 agent：「读一下这个 SKILL.md，以后按这个方式记讨论」。

## 使用

装上后对 agent 说：

- 「记一下这次讨论」「写个讨论笔记」「沉淀到 discussions」
- 「查一下之前关于 X 是怎么定的」
- 「整理一下 discussions 的索引」

目录长这样：

```
project/
├── discussions/
│   ├── README.md                      # 索引：| 日期 | 议题 | 落地 |
│   ├── 2026-12-25-date-naming.md      # 讨论正文
│   └── 2026-12-25-date-naming/        # 可选：本次讨论的数据/脚本
│       └── data.json
└── ...
```

## 审计脚本

```bash
python3 scripts/verify_discussions.py [项目目录]
```

检查孤儿目录（有目录没 `.md`）、文件名格式、索引表头和坏链接、`- 落地：` 里反引号路径是否存在。可以放进项目的 `verify.sh` 或 CI。退出码 0 通过、1 有问题。

## 示例

`examples/zh/` 和 `examples/en/` 各有一个最小项目（中英文各一份），CI 会跑审计确认它们通过。

## License

MIT
