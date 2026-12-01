---
name: gitlab-upload
description: 把本地项目/目录上传、推送、转移到用户私有 GitLab（192.168.1.105）。当用户说"上传到我的 GitLab""推到私有仓库""创建 GitLab 项目""把这个项目放到 GitLab 群组"时使用。
---

# 上传项目到私有 GitLab

## 服务器事实（省得每次重新探测）

- 局域网 Web/API：`http://192.168.1.105:8929`
- 局域网 SSH：`ssh://git@192.168.1.105:2224`
- 公网 frp 映射（GitLab 自报的 `web_url` 就是它）：Web `http://121.41.239.40:18929`，SSH `git@121.41.239.40:12224`
- 已知群组：`myProject`（我的项目）、`guzqPrivate`（个人知识仓库）、`ailab`、`itbu`、`ops`、`projectmanager`
- root 的 SSH 公钥已注册在本机 `~/.ssh`。`ssh -T -p 2224 git@192.168.1.105` 返回 `Welcome to GitLab, @root!` 即连通，不需要密码。

## 认证

- **Git 推拉**：走 SSH key，不需要密码。
- **建项目 / 调 API**：需要 token。按顺序取：
  1. 环境变量 `GITLAB_TOKEN`；
  2. 没有就用 root 密码走 OAuth 密码模式换一个 2 小时有效的临时 token：
     ```bash
     curl -s -X POST http://192.168.1.105:8929/oauth/token \
       -d grant_type=password -d username=root \
       --data-urlencode "password=$GITLAB_ROOT_PASSWORD" | jq -r .access_token
     ```
     密码来自环境变量或当次用户输入。**密码和 token 绝不写进文件、提交或技能内容。**
- token 过期（401）就重新换，不要尝试猜测或复用旧值。

## 流程

1. **确认目标**：本地目录、目标群组 `full_path`（默认 `myProject`）、项目 slug。用户没指定群组时问一句或默认放 `myProject`。
2. **连通性**：`ssh -T -p 2224 git@192.168.1.105` + `curl -s -o /dev/null -w '%{http_code}' http://192.168.1.105:8929/`（期望 302）。LAN 不通再考虑 frp 公网地址。
3. **查重**：`GET /api/v4/projects/<urlencode(full_path/slug)>`，200 就复用现有项目，别重复建。
4. **建项目（private）**：
   ```bash
   curl -s -X POST http://192.168.1.105:8929/api/v4/projects \
     -H "Authorization: Bearer $TOKEN" \
     --data-urlencode "name=<显示名>" --data-urlencode "path=<slug>" \
     --data-urlencode "namespace_id=<群组 id>" --data-urlencode "visibility=private"
   ```
   群组 id 用 `GET /api/v4/groups?per_page=100` 找。
   已经在 root 下的项目用转移接口保住历史，**不要重建重推**：
   ```bash
   curl -s -X PUT http://192.168.1.105:8929/api/v4/projects/<id>/transfer \
     -H "Authorization: Bearer $TOKEN" --data-urlencode "namespace=<群组 full_path>"
   ```
5. **安全检查（先于一切 git add，必做）**：
   - 看 `.gitignore` 是否覆盖 `.env*`、`*.key`、`*token*`、`*secret*`、`config.local.json`、缓存/日志；缺了就补。
   - 用 `git status --short` 逐条过目；用 `git ls-files | grep -iE 'secret|token|\.env|\.key|credential'` 复核。
   - 避免 `git add -A` / `git add .`，改为显式列文件或目录；确需全量时先确认 ignore 生效。
   - 内容里有密钥时，把密钥挪进 gitignore 的本地配置文件，仓库里只留占位符或说明。
6. **提交并推送**：
   ```bash
   git init -b main                # 已初始化则跳过
   git remote add origin ssh://git@192.168.1.105:2224/<group>/<slug>.git
   git add <显式文件/目录>
   git commit -m "<说明>"
   git push -u origin main
   ```
7. **服务端验收**（别只信 push 的返回值）：
   ```bash
   GET /api/v4/projects/<id>/repository/tree?recursive=true     # 确认文件列表，无敏感文件
   GET /api/v4/projects/<id>/repository/commits?per_page=1      # 确认提交在
   ```
8. **回报**：给出 `http://192.168.1.105:8929/<full_path>`，说明哪些文件没有上传及原因。

## 踩过的坑

- 中文群组名：`full_path` 是拼音短路径（`我的项目` → `myProject`），URL 参数里的中文必须 urlencode。
- GitLab 返回的 `web_url` 是 frp 公网地址，本机/内网直接用 `192.168.1.105:8929` 更快。
- 转移项目后旧的 `root/xxx` 地址失效，本地 `origin` 要同步 `git remote set-url`。
- 新项目默认是保护分支时 push 可能被拒；本项目组（`myProject`）实测可以直接推 `main`。
- 自动化环境里 `git add -A` 可能因潜在密钥泄露被拦截——显式添加就是正解，不是绕路。
