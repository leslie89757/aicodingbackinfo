<div align="center">

# AIcodingBackinfo

**沉淀，复用，进化。**

<sub>43 skills · Claude Code · macOS · 私有</sub>

</div>

---

> 每一次会话里摸索出的流程，都应该变成下一次的一句话。
> 这个仓库收纳那些被反复使用、值得固化成技能的东西——自己写的，和站在巨人肩膀上的。

## 速览

| | |
| :--- | :--- |
| **技能总数** | 43（自建 4 + 镜像 39） |
| **来源** | 自建；[Matt Pocock](https://github.com/mattpocock/skills)（MIT）；[XiaqiuOO](https://github.com/XiaqiuOO/interview-ready-skill)（收藏） |
| **运行环境** | Claude Code（macOS） |
| **同步** | GitLab（`origin`）+ GitHub（`github`），双私有远端 |

## 30 秒上手

```bash
git clone ssh://git@121.41.239.40:12224/guzqPrivate/aicodingbackinfo.git
# 或  git clone git@github.com:leslie89757/aicodingbackinfo.git

mkdir -p ~/.claude/skills
cp -R aicodingbackinfo/skills/github-upload ~/.claude/skills/
```

新开一个会话，输入 `/github-upload`，或者直接说「把这个项目推到 GitHub」。技能就会接管：查重、建私有仓库、筛查敏感文件、推送、服务端验收、进 SourceTree。

## 技能地图

```mermaid
graph LR
    S[skills/] --> OWN[自建 · 4]
    S --> MIR[镜像 · 39]
    OWN --> G1[github-upload]
    OWN --> G2[gitlab-upload]
    OWN --> G3[sourcetree-link]
    OWN --> G4[sourcetree-projects]
    MIR --> E[Engineering · 20]
    MIR --> P[Productivity · 7]
    MIR --> B[In-progress · 7]
    MIR --> M[Misc · 4]
    MIR --> C[Collected · 1]
```

## 自建技能

| 技能 | 一句话 |
| :--- | :--- |
| [**github-upload**](skills/github-upload/SKILL.md) | 把本地项目变成 GitHub 私有仓库：查重、建仓、查密、推送、验收，一条龙 |
| [**gitlab-upload**](skills/gitlab-upload/SKILL.md) | 同一套流水线，目标换成私有 GitLab（192.168.1.105），含项目转移与 SourceTree 书签处理 |
| [**sourcetree-link**](skills/sourcetree-link/SKILL.md) | 把本地仓库加为 SourceTree 书签、放进指定分组：退出 → 备份 → 写 plist → 重启，支持干跑与移动 |
| [**sourcetree-projects**](skills/sourcetree-projects/SKILL.md) | 按项目名只读索引 SourceTree 书签，精准返回本地仓库路径（精确 > 忽略大小写 > 包含，歧义列候选） |

## 镜像技能

<sub>[mattpocock/skills](https://github.com/mattpocock/skills) v1.3.1 · MIT · 内容未修改</sub>

<details>
<summary><b>Engineering · 20</b> — 日常写代码的主战场</summary>

- **ask-matt** — 不知道该用哪个技能时，帮你路由
- **code-review** — 按 Standards 与 Spec 双轴审查自固定点以来的改动
- **codebase-design** — 设计深模块的共享词汇表
- **diagnosing-bugs** — 难缠 bug 与性能回归的诊断循环
- **domain-modeling** — 建立并打磨领域模型（术语表、ADR）
- **grill-with-docs** — 边拷问方案边产出 ADR 和术语表
- **implement** — 按 spec 或 ticket 实现一项工作
- **implement-spec** — 在集成分支上把整份 spec 实现完
- **improve-codebase-architecture** — 扫描代码库找加深模块的机会，出 HTML 报告后逐个讨论
- **pr** — 撰写 PR 描述
- **prototype** — 做一次性原型来回答设计问题
- **research** — 基于高可信一手资料调研并存档
- **retro** — 对一次编码会话做复盘
- **setup-matt-pocock-skills** — 为仓库配置 issue tracker、triage 标签与领域文档
- **tdd** — 测试驱动开发工作流
- **to-spec** — 把当前对话整理成 spec 并发到 issue tracker
- **to-tickets** — 把计划/spec 拆成带阻塞关系的 tracer-bullet ticket
- **triage** — 让 issue 与外部 PR 走过一套 triage 状态机
- **wayfinder** — 把超出单次会话的大块工作规划成决策 ticket 地图
- **wizard** — 生成交互式 bash 向导，带人完成只有本人能做的步骤

</details>

<details>
<summary><b>Productivity · 7</b> — 把话说清楚，把事接稳</summary>

- **grill-me** — 对方案或设计做不留情面的连续追问
- **grilling** — 围绕计划、决策或想法持续拷问，直到每个分支都确定
- **handoff** — 把当前对话压缩成交接文档
- **teach** — 跨多次会话教你一项新技能或概念
- **to-questionnaire** — 把只能由别人回答的决策变成问卷
- **wait-what** — 消息没听懂时，用你熟悉的词汇重新讲一遍
- **writing-for-agents** — 写给 agent 读的文档（技能、AGENTS.md/CLAUDE.md）

</details>

<details>
<summary><b>In-progress · 7</b> — 上游 beta，先玩为敬</summary>

- **chief-of-staff** — 在单个会话里协调 subagent 推进长期目标
- **claude-handoff** — 把对话交给 `claude --bg` 后台 agent 立即接手
- **loop-me** — 跨会话把自己拷问出可实施的工作流 spec
- **setup-ts-deep-modules** — 给 TypeScript 仓库接 dependency-cruiser，让每个包成为深模块
- **writing-beats** — 写作：把文章写成可选择走向的节拍旅程
- **writing-fragments** — 写作：先收集原始碎片，不做结构
- **writing-shape** — 写作：把素材逐段打磨成文章

</details>

<details>
<summary><b>Misc · 4</b> — 边角料里的瑞士军刀</summary>

- **git-guardrails-claude-code** — 用 Claude Code hooks 拦截危险 git 命令
- **migrate-to-shoehorn** — 把测试里的 `as` 断言迁移到 @total-typescript/shoehorn
- **scaffold-exercises** — 生成带 section/problem/solution/explainer 的练习目录
- **setup-pre-commit** — 配置 Husky + lint-staged + 类型检查与测试的 pre-commit

</details>

<details>
<summary><b>Collected · 1</b> — 收藏的第三方技能</summary>

- **interview-ready-skill** — 检索同公司同岗位近期面经，结合公司、JD、简历与面试类型，生成面试准备 Markdown

</details>

## 仓库结构

```text
.
├── skills/                 # 43 个自包含技能，每个都是 SKILL.md + 附属文件
│   ├── github-upload/      # 自建：GitHub 发布流水线
│   ├── gitlab-upload/      # 自建：GitLab 发布流水线（含 SourceTree 脚本）
│   ├── sourcetree-link/    # 自建：SourceTree 书签链接（脚本 + 分组管理）
│   ├── sourcetree-projects/ # 自建：按名字索引 SourceTree 项目（只读）
│   ├── tdd/                # 镜像：测试驱动开发
│   ├── code-review/        # 镜像：双轴代码审查
│   └── ...
├── licenses/               # 第三方许可证原文
├── THIRD-PARTY.md          # 来源、版本与许可说明
└── README.md
```

## 使用约定

- **技能自包含**：每个目录都能单独 `cp -R` 到 `~/.claude/skills/`，不依赖仓库里的其他路径（`github-upload` 的 SourceTree 步骤复用 `gitlab-upload` 的脚本，两者需一起安装）。
- **不要重复安装**：Engineering 与 Productivity 共 27 个技能与插件 `mattpocock-skills@claude-plugins-official` 内容相同，用插件即可（自动更新），别在 `~/.claude/skills/` 再放一份同名技能。
- **凭据只写获取方式，不写值**：需要令牌的技能（如 `gitlab-upload`）通过环境变量读取，仓库里永远只有变量名。
- **双远端同步**：`git push origin main && git push github main`，两边都是私有仓库。

## 来源与许可

- Matt Pocock 的 39 个技能以 MIT 许可镜像，版权归 © 2026 Matt Pocock，许可证全文见 [licenses/mattpocock-skills.LICENSE](licenses/mattpocock-skills.LICENSE)。
- `interview-ready-skill` 上游未声明许可证，仅作个人收藏，不对外分发。
- 详见 [THIRD-PARTY.md](THIRD-PARTY.md)。

<div align="center">
<sub>Built for the long run. 持续收集中。</sub>
</div>
