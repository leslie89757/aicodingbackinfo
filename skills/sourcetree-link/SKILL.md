---
name: sourcetree-link
description: 把本地 git 仓库加为 macOS SourceTree 的书签，放进指定分组（已存在则识别、异分组则移动），先退出 SourceTree → 备份 browser.plist → 写入 → 重启。当用户说"把这个仓库链接到 SourceTree""加到 SourceTree""放进 XX 分组""SourceTree 里加上这个项目"时使用。不负责上传代码（用 github-upload / gitlab-upload）。
---

# 把仓库链接到 SourceTree

## 事实

- 书签文件：`~/Library/Application Support/SourceTree/browser.plist`（NSKeyedArchiver 二进制 plist）。
- 结构：分组节点 `isLeaf=false`、`repositoryType=255`；仓库书签 `isLeaf=true`、`repositoryType=1`；节点通过 `children` 数组和 `parent` 关联。
- 本机现有分组：`第三方项目`、`个人项目`、`公司项目`、`课程学习`（分组不存在时脚本会自动创建）。
- **SourceTree 运行中绝不能直接改 `browser.plist`**：它退出时会把内存里的书签写回，覆盖手动修改。随附脚本 `add_to_sourcetree.py` 已封装「退出 → 备份 → 改 → 重启」的顺序，不要绕过它手改。

## 流程

1. **确认参数**：
   - 仓库路径（默认当前目录，必须是存在的目录，最好是 git 仓库）。
   - 书签显示名（默认取目录名）。
   - SourceTree 分组显示名（中文原名，如「个人项目」「公司项目」）。用户没说分组时默认「个人项目」，并在回报里写明。
2. **先干跑一次**，确认不会冲突：
   ```bash
   python3 ~/.claude/skills/sourcetree-link/add_to_sourcetree.py \
     --repo "<仓库绝对路径>" --name "<显示名>" --group "<分组>" --dry-run
   ```
   - 输出 `already-exists` 类结果（`{"action": "exists", ...}`）说明已在目标分组，什么都不用做。
   - 输出 `would-add` / `would-move` / `would-create-group-and-add` 再执行正式写入。
3. **正式写入**：
   ```bash
   python3 ~/.claude/skills/sourcetree-link/add_to_sourcetree.py \
     --repo "<仓库绝对路径>" --name "<显示名>" --group "<分组>"
   ```
   - 返回 JSON：`added`（新增）、`moved`（从别的分组挪过来）、`exists`（已存在）、`conflict`（同一路径已在别的分组，需加 `--move` 才会移动，先和用户确认）。
   - 脚本会自动备份为 `browser.plist.bak-add-<时间戳>`。
   - 不想自动打开 SourceTree 可加 `--no-launch`；SourceTree 没在运行时也可加 `--no-quit`。
4. **验证**：脚本写完后会重新读一遍 plist 确认可解析；可再用只读方式确认书签名和路径已入档：
   ```bash
   plutil -p ~/Library/Application\ Support/SourceTree/browser.plist | grep -n -A2 -B2 "<显示名>"
   ```
5. **回报**：说明加到哪个分组、结果（新增 / 移动 / 已存在 / 冲突）、备份文件路径。

## 踩过的坑

- 同一路径在一个分组里已有旧名字时，换名字需要 `--move`；不加会返回 `conflict` 并提示。
- 中文分组名直接传原文即可（脚本按 plist 里的字符串精确匹配），不存在会自动新建。
- GitLab / GitHub 上传技能的收尾步骤也复用这份脚本（`--repo` / `--name` / `--group` 用法相同）。
- 脚本所在仓库：`~/aicodingbackinfo/skills/sourcetree-link/`，安装位置：`~/.claude/skills/sourcetree-link/`，两处保持同一份。
