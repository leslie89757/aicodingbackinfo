---
name: sourcetree-projects
description: 读取 macOS SourceTree 的书签（browser.plist），按项目名精准定位到本地仓库路径并进入使用。当用户只说一个 SourceTree 里的项目名（如"打开 aip2.0""去 ynby 项目里改一下""看一下 ds 仓库"）或问"SourceTree 里有哪些项目""这个项目在哪个分组"时使用。不负责新增书签（用 sourcetree-link）或上传代码（用 github-upload / gitlab-upload）。
---

# 按名字索引 SourceTree 项目

## 数据来源

- 书签文件：`~/Library/Application Support/SourceTree/browser.plist`（只读，**不要修改**；写入书签用 `sourcetree-link` 技能）。
- 分组是书签节点（`isLeaf=false`），仓库是叶子节点（`name` + `path`）。
- 路径：`~/.claude/skills/sourcetree-projects/sourcetree_projects.py`（源码在 `~/aicodingbackinfo/skills/sourcetree-projects/`，两处同一份）。

## 流程

1. **按名字查项目**（默认精确 > 忽略大小写 > 名称/目录名包含）：
   ```bash
   python3 ~/.claude/skills/sourcetree-projects/sourcetree_projects.py find "<项目名>" --path-only
   ```
   - 退出码 `0`：唯一命中，stdout 是仓库绝对路径，直接用它做后续操作。
   - 退出码 `2`：命中多个，stderr 会列出候选（名字 / 分组 / 路径）。用 `--group "<分组>"` 缩小范围，或把候选告诉用户让其选，**不要猜**。
   - 退出码 `1`：没找到。先用 `list` 看现有名字，再考虑是不是名字记错（如 `aip2.0` vs `AIP2`）。
   - 需要结构化信息（分组、路径是否存在、是否为 git 仓库）时去掉 `--path-only`，输出 JSON。
2. **列出全部 / 某个分组**：
   ```bash
   python3 ~/.claude/skills/sourcetree-projects/sourcetree_projects.py list
   python3 ~/.claude/skills/sourcetree-projects/sourcetree_projects.py list --group "公司项目"
   python3 ~/.claude/skills/sourcetree-projects/sourcetree_projects.py list --json
   ```
   输出里路径不存在会标 `(路径不存在)`，可提醒用户书签已失效（用 `sourcetree-link --move` 或 SourceTree 里修正）。
3. **进入并使用该项目**：
   - 用拿到的路径作为工作目录（`cd <path>` 或工具的工作目录参数），先看 `git status --short` 与仓库说明（`CLAUDE.md` / `AGENTS.md` / `README.md`）。
   - 后续读写、构建、测试都只在该路径内进行；不要凭项目名猜路径，一律以脚本结果为准。
4. **回报**：说明命中的项目名、所在分组、绝对路径，以及是否已切进去做后续操作。

## 注意

- 同名书签可能出现在不同分组：`find` 会返回多个候选并让用户或 `--group` 决定；同一路径重复登记会被去重。
- 只读解析 plist，不需要退出 SourceTree；SourceTree 运行时也能安全查询。
- 找不到时不要自行搜索整个磁盘或改 plist，先用 `list` 核对，必要时请用户用 `sourcetree-link` 先添加书签。
