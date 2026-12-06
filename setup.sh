#!/bin/bash
# 检查 Python 和 ffmpeg，把 skills/sfx-cue 链接到 Claude Code / Codex 的 skills 目录。可以重复运行。
#   只装给某一个：./setup.sh claude   或   ./setup.sh codex
cd "$(dirname "$0")" || exit 1
SRC="$PWD/skills/sfx-cue"
fail=0
command -v python3 >/dev/null && python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 8) else 1)' \
  && echo "✅ Python $(python3 -V | cut -d' ' -f2)" || { echo "❌ 需要 Python 3.8+"; fail=1; }
for c in ffmpeg ffprobe; do
  command -v $c >/dev/null && echo "✅ $c" || { echo "❌ 缺 $c：macOS 用 brew install ffmpeg，Windows 用 winget install ffmpeg"; fail=1; }
done
command -v ffplay >/dev/null || echo "⚠️ 没有 ffplay：sfx.py play 不能试听，用 audition 导出试听带代替"

link() {  # $1 = skills 目录
  mkdir -p "$1"
  local dst="$1/sfx-cue"
  if [ -L "$dst" ]; then ln -sfn "$SRC" "$dst"; echo "✅ 已更新链接 $dst"
  elif [ -e "$dst" ]; then echo "⚠️ $dst 已存在且不是链接，没动它（想换成本仓库的，先挪走再运行）"
  else ln -s "$SRC" "$dst" && echo "✅ 已链接 $dst"; fi
}
case "${1:-all}" in
  claude) link "$HOME/.claude/skills" ;;
  codex)  link "$HOME/.codex/skills" ;;
  *)      link "$HOME/.claude/skills"; [ -d "$HOME/.codex" ] && link "$HOME/.codex/skills" ;;
esac

python3 "$SRC/scripts/sfx.py" list --cat hit >/dev/null 2>&1 && echo "✅ 音效库可读（$(python3 -c "import json;print(len(json.load(open('$SRC/catalog.json'))['sounds']))") 个音效）" || { echo "❌ catalog.json 读不了"; fail=1; }
[ "$fail" = 0 ] && echo "就绪。对 AI 说「给这条视频配音效」即可；手动用法见 README。" || { echo "请先解决上面的 ❌"; exit 1; }
