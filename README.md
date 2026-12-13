# AIcodingBackinfo

个人 AI 编码备份与 Claude Code 技能库。本仓库保存我在日常开发中沉淀的可复用技能（skills），按需安装到本机 `~/.claude/skills/`。

## 技能列表

| 技能 | 用途 |
| --- | --- |
| [gitlab-upload](skills/gitlab-upload/SKILL.md) | 把本地项目上传/转移到私有 GitLab（192.168.1.105:8929，SSH 2224）：连通性检查、建项目、敏感文件筛查、推送与服务端验收，并把本地仓库加入 SourceTree 指定分组 |
| [github-upload](skills/github-upload/SKILL.md) | 把本地项目上传/推送到 GitHub（leslie89757）：SSH 推拉、gh CLI（或 curl API 后备）建私有仓库、敏感文件筛查、推送与服务端验收，并复用 gitlab-upload 的脚本把仓库加入 SourceTree 指定分组 |

## 安装技能

技能目录结构为 `skills/<name>/SKILL.md`，安装即复制到用户级技能目录：

```bash
mkdir -p ~/.claude/skills
cp -R skills/gitlab-upload ~/.claude/skills/
cp -R skills/github-upload ~/.claude/skills/
```

安装后新开会话即可用 `/gitlab-upload`、`/github-upload` 调用，或由描述自动触发（说"上传到我的 GitLab""推到 GitHub"等）。更新技能时改这里的副本，再重新复制一次。

## 注意

本仓库是私有仓库，但**任何密钥、密码、token 都不得提交**——需要凭据的技能只写获取方式（如环境变量 `GITLAB_TOKEN`），不写具体值。

`gitlab-upload` 会调用同目录的 `add_to_sourcetree.py`，在推送完成后把本地仓库加入 SourceTree 的指定分组。SourceTree 运行时会先被退出并备份书签，脚本执行完再重新启动。`github-upload` 不重复维护这份脚本，直接复用 `gitlab-upload` 里的同一份（因此 SourceTree 步骤要求 `gitlab-upload` 已一并安装）。
