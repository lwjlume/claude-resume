#!/usr/bin/env bash
set -euo pipefail
# 从本地检出的版本安装；不联网，不改 CLAUDE.md 或 settings.json。
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
skills="${CLAUDE_DIR:-$HOME/.claude}/skills"
name=project-workflow
src="$root/skills/$name"
test -f "$src/SKILL.md" || { printf '请先克隆仓库，再运行 bash install.sh\n' >&2; exit 1; }
for path in "$skills/$name" "$skills/$name.md"; do
  if [[ -e "$path" || -L "$path" ]]; then
    printf '未覆盖已有文件：%s，请先备份并移出技能目录。\n' "$path" >&2
    exit 1
  fi
done
mkdir -p "$skills"
mkdir "$skills/$name"
cp "$src/SKILL.md" "$src/workflow.py" "$src/context-status.py" "$skills/$name/"
printf '已安装：%s/%s。请在新会话输入 /%s\n' "$skills" "$name" "$name"
