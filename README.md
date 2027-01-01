# Claude Resume 2.0 · 存档回档

在 Claude Code 里换窗口继续开发，保留项目目标、工作断点和决定的依据，不必每次重读整段聊天。它是一个 Skill，不替换 CLI 原生的 `claude --resume`。

## 安装或从 1.x 升级

需要支持目录型 Skill 的 Claude Code。配套脚本使用 Python 3.10+ 标准库，Git 用于版本库检查。以下命令适用于 macOS、Linux 和 Windows Git Bash：

```bash
git clone https://github.com/lwjlume/claude-resume.git
cd claude-resume
bash install.sh
```

也可以手动复制 `skills/project-workflow/` 到 `~/.claude/skills/project-workflow/`，只在单个项目使用则放到该项目的 `.claude/skills/`。重开会话，输入 `/project-workflow init`。

**升级前**：将旧 `~/.claude/skills/project-workflow.md` 或同名目录备份到技能目录外；如果曾将整个旧仓库克隆到技能目录，也请先移出。对照旧 `CLAUDE.md` 中的快捷指令，将 `/claude-init`、`/claude-check`、`/claude-resume` 换成 `/project-workflow init`、`/project-workflow save`、`/project-workflow resume`。保留原项目文档。安装脚本不会覆盖旧文件、修改设置或启用会话归档。

## 试一次换窗口

在项目根目录打开 Claude Code：

1. `/project-workflow init`，说明项目目标、约束和验收标准。未确定的事项保持未定。
2. 完成一段工作后说「存档」或 `/project-workflow save`，得到一条交接口令。
3. 在同一目录新开会话，粘贴口令，例如「回档，继续核对导出功能的测试结果，只读检查」。也可用 `/project-workflow resume 导出功能`。
4. 核对目标、上次断点和下一步。试试「整理存档」或 `/project-workflow check`：默认只检查，不删文件、不做快照。

Skill 引导模型维护五份 Markdown：`PROJECT_PLAN.md` 记录为什么做、做给谁；`HANDOVER.md` 留下断点；`PROGRESS.md` 区分已验证与待办；`CODE_MAP.md` 指向实现与专题；`CHANGELOG.md` 记录重要变化。回档先读目标与断点，再查相关片段。模型执行有差异，重要决定应核实原文。

## 可选：上下文状态栏

将下列字段合并到个人 `~/.claude/settings.json`，把示例路径改为实际绝对路径，必要时把 `python` 换成 `python3`。已有状态栏请先备份并手动整合，不要替换整份设置。

```json
{
  "statusLine": {
    "type": "command",
    "command": "python -I \"/absolute/path/to/project-workflow/context-status.py\""
  }
}
```

示例：`Opus │ 上下文 92K (+3.2K) │ 压缩窗口 23% │ 正常`。增量以本轮键入前的最近一次请求为基准，仅回看本机会话末尾 2 MiB，找不到基线则不显示。百分比来自客户端；关闭自动压缩时可能按总容量计算。100K、150K、200K 分档提示，不自动存档或切换，也不是计费统计。

## 可选：本机原文与决策溯源

**默认关闭。** 有需要再明确要求在当前项目配置 `Stop` 和 `PreCompact`，两者均使用 `python -I "脚本绝对路径/workflow.py" hook`，超时 30 秒。先审阅已有 Hook 并备份；只支持从项目根运行、默认 `~/.claude/projects` 布局的主会话。用非敏感对话测试，确认记录后再依赖它。只需要文档时不要安装 Hook。

- 启用后会重扫当前主会话，按消息编号去重，保存可识别的用户文本、用户图片与助手文本，不收工具结果和隐藏推理。可能包含敏感信息。SQLite 私库保存在 `~/.claude/workflow-private/项目路径摘要/`，未加密、不会自动过期。移动项目后先核对旧私库。停用 Hook 不会清除已存记录。
- 脚本本身不联网。检索片段进入模型上下文后仍可能发送给所用模型服务。共享 Markdown 不应记录私密内容。项目 `.gitignore` 建议加入 `.workflow-private/`、`项目历史/`、`.claude/settings.local.json` 和 `*.bak`；另查已跟踪文件与历史。
- 从项目根运行 `python -I "脚本绝对路径/workflow.py" check`，可换成 `inspect`、`search "关键词" --role user`、`history`。决策追加与更正用法见 [SKILL.md](skills/project-workflow/SKILL.md)。`snapshot` 只在明确需要时运行，包含五份文档与私库数据库，不是整个项目备份。
- 卸载时先移除自己添加的 Hook 和状态栏命令，再移出技能目录。私库、文档和独立备份另行管理。

## 验证与搭配

在仓库根运行 `python -I -X utf8 skills/project-workflow/test_workflow.py`，用临时项目验证去重、检索、决策、快照与 Git 隔离。配合 [Claude Delegate](https://github.com/lwjlume/claude-delegate) 可以把具体执行放在子会话，主会话保留判断和验收。两者可独立使用，不承诺固定的 Token 或费用节省比例。

[MIT](LICENSE)
