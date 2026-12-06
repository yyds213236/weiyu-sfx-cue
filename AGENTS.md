# sfx-cue 执行手册（给 Claude Code / Codex 等 AI）

这个仓库只有一个 skill：`skills/sfx-cue`。用户要「配音效 / 加音效 / 音效卡点 / 做音效轨」时：

1. 读 `skills/sfx-cue/SKILL.md`，按里面的 7 步走。挑声音先看 `references/recipes.md`，规矩看 `references/rules.md`。
2. 所有命令用 `python3 skills/sfx-cue/scripts/sfx.py …`（已运行过 `./setup.sh` 的话，skill 也在 `~/.claude/skills/sfx-cue`、`~/.codex/skills/sfx-cue`）。
3. 卡点表里的 `t` 写画面事件的秒数，别自己算提前量。
4. `check` 有 ⚠ 必须改到没有，或者在交付说明里逐条写清为什么保留。
5. 交付时贴出 `check` 的输出、`mix` 报的峰值，和一张「秒 / 画面 / 音效」表。没有真的跑过 `mix` 或 `remotion` 就不要说「已配好」。
6. 不能听声音的话，告诉用户需要他听一遍，并说明你是按对应表和电平选的。

维护者：重建音效库用 `tools/build_catalog.py <原始音效目录>`（需要 numpy），它会覆盖 `sounds/` 和 `catalog.json`。
