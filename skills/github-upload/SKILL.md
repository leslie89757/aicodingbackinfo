---
name: github-upload
description: 把本地项目/目录上传、推送到 GitHub（账号 leslie89757），创建私有仓库、筛查敏感文件、推送并做服务端验收，并把本地仓库加入 SourceTree 的指定分组。当用户说"上传到我的 GitHub""推到 GitHub""创建 GitHub 仓库""把这个项目放到 GitHub""导入到 SourceTree"时使用。不用于 GitLab 上传（用 gitlab-upload），不用于 PR / issue 管理等日常 GitHub 操作（直接用 github MCP 插件的工具）。
---

# 上传项目到 GitHub

## 账号与事实（2026-12-13 实测）

- GitHub 账号：`leslie89757`（id `2519392`），主页 https://github.com/leslie89757
- **Git 推拉**：SSH key 已注册在本机 `~/.ssh`，`ssh -T git@github.com` 返回 `Hi leslie89757!` 即连通，不需要密码。
- **建仓库 / 调 API**：环境变量 `GITHUB_PERSONAL_ACCESS_TOKEN`（fine-grained PAT，Claude Code 的 settings.json 里已配置）。请求头用 `Authorization: Bearer $GITHUB_PERSONAL_ACCESS_TOKEN`、`Accept: application/vnd.github+json`，基址 `https://api.github.com`。
- **`gh` CLI 已安装（2026-12-13）**：`gh 2.107.0`，路径 `/Users/guzq/.local/bin/gh`（在 PATH 里），已用同一个 PAT 登录 `leslie89757`，令牌存在 macOS Keychain（`gh auth status` 可查）。流程优先用 gh 命令，文中保留的 curl 示例是等价后备。
  - 它是官方二进制**手动**安装的（当时 Homebrew 的 ghcr.io 源下载不动），`brew upgrade gh` 管不到它；升级时重新走"官方 zip → 用官方 checksums.txt 校验 sha256 → 替换 `~/.local/bin/gh`"即可。
  - `gh auth status` 里 git 协议显示 https，但本流程的远端仍然用 SSH key 推，两者不冲突。
- 会话里装着官方插件 `github@claude-plugins-official`，提供等价的 MCP 工具（`create_repository`、`push_files`、`search_repositories`、`list_commits`、`get_file_contents` 等）。三条路（gh / curl / MCP）任选其一就够了，**别同一个仓库换着建**，会造成重复或 422。

## 流程

1. **确认目标**：本地目录、仓库 slug（默认：目录名转小写，空格/下划线 → 连字符）、可见性（默认 private）、SourceTree 分组名。用户没指定时用默认值，不必逐项追问。
2. **连通性**：
   ```bash
   ssh -T git@github.com        # 期望 "Hi leslie89757!"
   curl -s -o /dev/null -w '%{http_code}\n' https://api.github.com   # 期望 200
   ```
3. **查重**（GitHub 仓库名不区分大小写，已有同名就复用，别建 `xxx-2`）：
   ```bash
   gh repo view leslie89757/<slug> --json name,visibility,defaultBranchRef   # 成功=已存在，报错=不存在
   ```
   curl 后备：
   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' \
     -H "Authorization: Bearer $GITHUB_PERSONAL_ACCESS_TOKEN" \
     https://api.github.com/repos/leslie89757/<slug>     # 200 已存在 / 404 不存在
   ```
4. **建仓库（默认 private）**：
   ```bash
   gh repo create leslie89757/<slug> --private --description "<一句话说明>"
   ```
   - 在本地仓库目录里可以加 `--source . --remote origin` 一步配好远端，但**不要加 `--push`**，先过第 5 步的敏感文件筛查再推。
   - 组织仓库写 `gh repo create <org>/<slug> --private ...`；用 MCP 时对应工具 `create_repository`，参数含义相同。
   - curl 后备（完整等价）：
   ```bash
   curl -s -X POST https://api.github.com/user/repos \
     -H "Authorization: Bearer $GITHUB_PERSONAL_ACCESS_TOKEN" \
     -H "Accept: application/vnd.github+json" \
     -d '{"name":"<slug>","private":true,"description":"<一句话说明>","auto_init":false,"has_wiki":false}'
   ```
   - `auto_init: false` 很关键：本地已有提交时，服务端再初始化 README 会让首次 `git push` 因历史不一致被拒。
   - 组织仓库用 `POST /orgs/<org>/repos`，body 加 `"private":true`。
   - 用 MCP 时对应工具 `create_repository`，参数含义相同。
5. **安全检查（先于一切 git add，必做）**：
   - 看 `.gitignore` 是否覆盖 `.env*`、`*.key`、`*token*`、`*secret*`、`config.local.json`、缓存/日志；缺了就补。
   - `git status --short` 逐条过目；`git ls-files | grep -iE 'secret|token|\.env|\.key|credential'` 复核。
   - 避免 `git add -A` / `git add .`，改为显式列文件或目录；确需全量时先确认 ignore 生效。
   - 内容里有密钥时，把密钥挪进本地忽略的配置文件，仓库里只留占位符或说明。
   - **把 `GITHUB_PERSONAL_ACCESS_TOKEN` 本身当作绝对不能提交的东西**：remote URL 用 SSH，绝不用 `https://<token>@github.com/...` 写入 `.git/config`。
6. **提交并推送**：
   ```bash
   git init -b main                # 已初始化则跳过
   git remote add origin git@github.com:leslie89757/<slug>.git
   git add <显式文件/目录>
   git commit -m "<说明>"
   git push -u origin main
   ```
   **提交身份要注意**：本机全局 git 身份是 gitee 的 noreply 邮箱（`13996226+guzq9@user.noreply.gitee.com`）。用它能推成功，但提交不会关联到 GitHub 账号、也不算 contribution。要正确归属，只在这个仓库里设置，不要动全局配置：
   ```bash
   git config user.email "2519392+leslie89757@users.noreply.github.com"
   ```
   （GitHub noreply 邮箱格式：`<用户id>+<用户名>@users.noreply.github.com`。）
7. **服务端验收**（别只信 push 的返回值）：
   ```bash
   gh repo view leslie89757/<slug> --json nameWithOwner,visibility,defaultBranchRef,diskUsage
   gh api "repos/leslie89757/<slug>/git/trees/main?recursive=1" --jq '.tree[].path'   # 文件清单：确认没漏传、没有敏感文件
   git ls-remote origin              # 确认远端 main 头存在
   ```
   用 MCP 时等价于 `get_file_contents` / `list_commits`。curl 后备就是把上面两条 `gh api` 换成 `curl -H "Authorization: Bearer $GITHUB_PERSONAL_ACCESS_TOKEN" https://api.github.com/...`。
8. **导入 SourceTree（macOS 默认执行）**：
   - 复用 gitlab-upload 技能里的脚本 `add_to_sourcetree.py`（一份代码，两处可用），按顺序找：
     1. `~/.claude/skills/gitlab-upload/add_to_sourcetree.py`（已安装时）
     2. 本仓库 `skills/gitlab-upload/add_to_sourcetree.py`
   - 找不到脚本就跳过这一步并说明原因，不要现写一份。
   - 用户说"放在 XX 分组"时，`--group` 用 **SourceTree 的分组显示名**（如「个人项目」），不是 GitHub 的 owner 名。
   - 上传、推送、验收成功后默认执行；用户明确说只要 GitHub、或机器没有 SourceTree 时跳过：
     ```bash
     python3 <脚本路径> --repo "$PWD" --name "<项目显示名>" --group "<分组>"
     ```
   - 返回 `conflict` 说明同一路径已在别的分组，需要加 `--move`；返回 `exists` 说明已在目标分组。不想自动打开 SourceTree 可加 `--no-launch`。
9. **回报**：给出 `https://github.com/leslie89757/<slug>`，说明 public/private、哪些文件没有上传及原因、提交是否用了正确的 noreply 邮箱，以及 SourceTree 的分组和结果。

## 踩过的坑

- **gh 的安装来源特殊**：手动放在 `~/.local/bin/gh`，Homebrew 不认识它，`brew upgrade` / `brew doctor` 都不管；升级按开头"账号与事实"里说的方法重装，别走 brew（ghcr 源的 gh 瓶装包在国内经常下不动，2026-12-13 实测卡在 172 KB）。
- **`gh` 的 git 协议显示 https**：不影响 SSH 远端推送。若想让 gh 代管 HTTPS 凭据可用 `gh auth setup-git`，但那会改全局 git credential 配置，先征得用户同意。
- **PAT 权限**：fine-grained PAT 建仓库需要 *Administration: write* 权限。建仓返回 403 时，告诉用户去 token 设置补权限，不要换用密码、其他账号或把 token 贴进文件。401 表示 token 失效/过期，直接说明并让用户更新环境变量。
- **首次 push 被拒（`! [rejected] main -> main (fetch first)` 或 `non-fast-forward`）**：通常就是建仓时 `auto_init` 开了或本地没提交；确认服务端为空，必要时 `git pull --allow-unrelated-histories` 后再推，或删掉服务端自动生成的 README（个人新仓库直接重建更干净）。
- **大文件**：单文件 >50 MB 推时会警告，>100 MB 直接拒收（错误码 GH001，`this exceeds GitHub's file size limit`）。遇到就提示用 Git LFS 或把文件排除。
- **网络**：2026-12-13 实测本机直连 `api.github.com` 和 `github.com:22` 都正常；若 SSH 超时先检查代理/DNS，再考虑 443 端口方案（`ssh.github.com:443`），不要贸然改认证方式。
- **空目录不会进 git**：`git add` 后 `git status` 为空就补一个 README 再提交。
- **仓库改名/转移后**远程地址会失效：本地 `git remote set-url origin ...` 同步。
- **SourceTree 运行中绝不能改 `browser.plist`**：脚本已封装"退出 → 备份 → 改 → 重启"的顺序，不要绕过脚本手动编辑。
- GitHub 的 `size` 字段单位是 KB，验收时别误读成字节。
