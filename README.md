# AIcodingBackinfo

个人 AI 编码备份与 Claude Code 技能库。本仓库保存我在日常开发中沉淀的可复用技能（skills），按需安装到本机 `~/.claude/skills/`。

## 自建技能

| 技能 | 用途 |
| --- | --- |
| [gitlab-upload](skills/gitlab-upload/SKILL.md) | 把本地项目上传/转移到私有 GitLab（192.168.1.105:8929，SSH 2224）：连通性检查、建项目、敏感文件筛查、推送与服务端验收，并把本地仓库加入 SourceTree 指定分组 |
| [github-upload](skills/github-upload/SKILL.md) | 把本地项目上传/推送到 GitHub（leslie89757）：SSH 推拉、gh CLI（或 curl API 后备）建私有仓库、敏感文件筛查、推送与服务端验收，并复用 gitlab-upload 的脚本把仓库加入 SourceTree 指定分组 |

## 镜像技能：Matt Pocock 技能集（MIT）

镜像自 [mattpocock/skills](https://github.com/mattpocock/skills) v1.3.1（2026-12-01 插件缓存），共 39 个技能，内容未修改。来源与许可见 [THIRD-PARTY.md](THIRD-PARTY.md) 和 [licenses/mattpocock-skills.LICENSE](licenses/mattpocock-skills.LICENSE)。

### Engineering（20）

- **ask-matt** — 不知道该用哪个技能或流程时，帮你路由
- **code-review** — 按 Standards 与 Spec 两个维度审查自某个固定点以来的改动
- **codebase-design** — 设计深模块的共享词汇表
- **diagnosing-bugs** — 难缠 bug 与性能回归的诊断循环
- **domain-modeling** — 建立并打磨项目领域模型（术语表、ADR）
- **grill-with-docs** — 边拷问方案边产出 ADR 和术语表
- **implement** — 按 spec 或 ticket 实现一项工作
- **implement-spec** — 在集成分支上把整份 spec 实现完
- **improve-codebase-architecture** — 扫描代码库找加深模块的机会，出 HTML 报告后逐个讨论
- **pr** — 撰写 PR 描述
- **prototype** — 做一次性原型来回答设计问题
- **research** — 基于高可信一手资料调研，并把结论写成 Markdown 存档
- **retro** — 对一次编码会话做复盘
- **setup-matt-pocock-skills** — 为仓库配置 issue tracker、triage 标签与领域文档布局
- **tdd** — 测试驱动开发（TDD）工作流
- **to-spec** — 把当前对话整理成 spec 并发到 issue tracker
- **to-tickets** — 把计划/spec 拆成带阻塞关系的 tracer-bullet ticket
- **triage** — 让 issue 和外部 PR 走过一套 triage 状态机
- **wayfinder** — 把超出单次会话的大块工作规划成决策 ticket 地图
- **wizard** — 生成交互式 bash 向导，带人完成只有本人能做的步骤

### Productivity（7）

- **grill-me** — 对方案或设计做不留情面的连续追问
- **grilling** — 围绕计划、决策或想法持续拷问，直到每个分支都确定
- **handoff** — 把当前对话压缩成交接文档，供另一个 agent 接手
- **teach** — 在某个工作区里跨多次会话教你一项新技能或概念
- **to-questionnaire** — 把只能由别人回答的决策变成问卷
- **wait-what** — 消息没听懂时触发，用你熟悉的词汇重新讲一遍
- **writing-for-agents** — 写给 agent 读的文档（技能、AGENTS.md/CLAUDE.md）

### In-progress（7，上游 beta，可能变动）

- **chief-of-staff** — 在单个会话里协调 subagent 推进长期目标
- **claude-handoff** — 把对话交给 `claude --bg` 后台 agent 立即接手
- **loop-me** — 跨会话把自己拷问出可实施的工作流 spec
- **setup-ts-deep-modules** — 给 TypeScript 仓库接 dependency-cruiser，让每个包成为深模块
- **writing-beats** — 写作：把文章写成可选择走向的节拍旅程
- **writing-fragments** — 写作：先收集原始碎片，不做结构
- **writing-shape** — 写作：把素材逐段打磨成文章

### Misc（4）

- **git-guardrails-claude-code** — 用 Claude Code hooks 拦截危险 git 命令
- **migrate-to-shoehorn** — 把测试里的 `as` 断言迁移到 @total-typescript/shoehorn
- **scaffold-exercises** — 生成带 section/problem/solution/explainer 的练习目录
- **setup-pre-commit** — 配置 Husky + lint-staged + 类型检查与测试的 pre-commit

### Collected（1，第三方）

- **interview-ready-skill** — 检索同公司同岗位近期面经，结合公司、JD、简历和面试类型生成面试准备 Markdown（来源见 [THIRD-PARTY.md](THIRD-PARTY.md)）

## 安装技能

技能目录结构为 `skills/<name>/SKILL.md`，安装即复制到用户级技能目录：

```bash
mkdir -p ~/.claude/skills
cp -R skills/gitlab-upload ~/.claude/skills/
cp -R skills/github-upload ~/.claude/skills/
cp -R skills/tdd ~/.claude/skills/        # 任意单个镜像技能同理
```

安装后新开会话即可用 `/gitlab-upload`、`/github-upload` 等调用，或由描述自动触发（说"上传到我的 GitLab""推到 GitHub"等）。更新技能时改这里的副本，再重新复制一次。

**注意不要重复安装**：镜像技能里的 engineering 和 productivity 共 27 个与已安装的插件 `mattpocock-skills@claude-plugins-official` 内容相同。用插件就够了（会自动更新），不要在 `~/.claude/skills/` 里再放一份同名技能，否则同一技能会出现两个实例。

## 注意

本仓库是私有仓库，但**任何密钥、密码、token 都不得提交**——需要凭据的技能只写获取方式（如环境变量 `GITLAB_TOKEN`），不写具体值。

`gitlab-upload` 会调用同目录的 `add_to_sourcetree.py`，在推送完成后把本地仓库加入 SourceTree 的指定分组。SourceTree 运行时会先被退出并备份书签，脚本执行完再重新启动。`github-upload` 不重复维护这份脚本，直接复用 `gitlab-upload` 里的同一份（因此 SourceTree 步骤要求 `gitlab-upload` 已一并安装）。

第三方技能版权归原作者所有，详见 [THIRD-PARTY.md](THIRD-PARTY.md)。
