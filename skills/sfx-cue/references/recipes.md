# 画面事件 → 音效对应表

先定声音性格（干净 / 复古胶片 / 综艺），整片主用那一列；某一列空着就借「干净」列。同一格里有几个的，轮换着用，别一种声音从头用到尾。id 前缀后面带 `*` 的表示一组（如 `whoosh/retro-soft-*` = 01–06）。

## 转场与镜头

| 画面事件 | 干净 | 复古胶片 | 综艺 |
|---|---|---|---|
| 章节卡 / 大段落切换 | `whoosh/deep-whoosh`、`whoosh/anim-trans` | `whoosh/retro-big-*`、`whoosh/retro-deep-*` | `hit/gong`、`comic/opera-a` |
| 甩镜、大位移 | `whoosh/swoosh-clean`、`whoosh/whoosh-a/b` | `whoosh/retro-*`、`whoosh/swish-heavy-*` | `whoosh/sou`、`whoosh/huhuhu` |
| 甩进来砸住（转场 + 落点一体） | `whoosh/whoosh-a` + `paper/slap` | `whoosh/retro-thump-*`、`whoosh/swish-click` | `whoosh/sou` + `hit/dengdeng-01` |
| 轻转场、字卡滑入 | `whoosh/transition-coat`、`ui/slide-unlock` | `whoosh/retro-soft-*`、`whoosh/swish-*` | `whoosh/sou-light` |
| 人物缩进圆窗 / 画中画进出 | `whoosh/blow-fast`、`whoosh/hu-once` | `whoosh/retro-fast` | `whoosh/sou-light` |
| 镜头推近 / 拉远 | `motion/zoom`（音量低） | `camera/super8-zoom-in/out`（写 dur） | — |
| 横移、竖扫、滚动 | `motion/pan` | `click/dial-*` 一格一声 | — |
| 故障转场、信号断了 | `texture/screen-glitch`、`texture/electric-buzz` | `texture/tv-static`（写 dur） | `texture/screen-glitch` |

## 物件入场

| 画面事件 | 干净 | 复古胶片 | 综艺 |
|---|---|---|---|
| 截图 / 卡片落下 | `paper/slap` | `paper/slap` + `click/retro-click-*` | `hit/dengdeng-02` |
| 纸张滑入 | `paper/slide` | `paper/slide` | — |
| 单张图翻出来 | `paper/page-turn`、`paper/page-single` | `paper/newspaper-*` | `paper/book-flip-single` |
| 一组图依次入场 | `paper/magazine-flip`（多声自动轮换） | `paper/book-flip-a/b` | `ui/switch-*` |
| 报纸 / 新闻截图 | `paper/newspaper-*` | `paper/newspaper-*` | — |
| 大图落位、白牌出现 | `paper/book-split`（很响，db -6） | `camera/shutter-retro` | — |
| 展开、揭开 | `paper/unfurl` | `paper/unfurl` | — |
| 盖章、回正 | `paper/snap` | `paper/snap` + `click/retro-click-*` | `hit/muyu` |
| 照片 / 放大镜 / 截屏 | `camera/shutter-click`、`camera/shutter-digital` | `camera/shutter-old`、`camera/shutter-retro` | `camera/shutter-digital` |
| 定格、清零 | `camera/shutter-hard` | `camera/shutter-retro`、`camera/underwater-*` | — |
| 标签 / 胶囊词 / 气泡弹出 | `ui/pop` | `click/retro-click-*` | `ui/ding` |
| 聊天消息发出 / 收到 | `ui/ios-send`、`ui/phone-notify` | — | `ui/phone-notify` |

## 强调

| 画面事件 | 干净 | 复古胶片 | 综艺 |
|---|---|---|---|
| 关键判词大字砸下 | `hit/boom-low` | `hit/boom-low`、`whoosh/retro-thump-*` | `hit/jp-emphasis`、`hit/dengdeng-01` |
| 小重点、标记出现 | `hit/pulse-short`、`ui/ding` | `click/dial-*` | `hit/jp-tsuzumi` |
| 揭晓答案 | `hit/boom-low` | `hit/drum` | `hit/jp-dengdeng-*`、`comic/jp-yoo` |
| 悬念、反转前一拍 | `hit/suspense-sting` | `hit/suspense-sting` | `hit/suspense-sting` |
| 拍桌、打脸 | `hit/slap-hand` | — | `hit/slap-hand` |
| 一条一条点重点 | `click/game-click` | `click/dial-*` | `hit/muyu` |
| 整组褪色、「全都不行」 | `hit/boom-low`（db -6） | — | `comic/huh` |

## 数字、钱、对错

| 画面事件 | 干净 | 复古胶片 | 综艺 |
|---|---|---|---|
| 数字滚动 / 里程表 | `motion/wheel-spin` | `click/dial-*` 一格一声 | `motion/roulette`（写 dur） |
| 数字往上涨、柱子长高 | `motion/variety-rise` | — | `motion/variety-rise` |
| 金额砸出来 | `money/money-hit` | `money/cash-register` | `money/coin-drop` |
| 赚钱、到账 | `money/cash-register`、`money/coin-drop` | `money/cash-register` | `money/coin-drop` |
| 小数字飘出（-20、+1） | `ui/tech-beep` | `click/retro-click-*` | `ui/ding` |
| 打勾 / 对 | `ui/positive-01/02/03`、`ui/correct` | `click/dial-*` | `ui/correct` |
| 打叉 / 错 | `click/game-click`、`ui/wrong` | `paper/snap` | `ui/wrong`、`comic/huh` |
| 完成 / 100% | `ui/done`、`ui/appstore-done` | — | `ui/done` |
| 选项切换、页签切换 | `ui/switch-*` | `click/switch-old` | `ui/switch-*` |

## 打字、书写、机械

| 画面事件 | 干净 | 复古胶片 | 综艺 |
|---|---|---|---|
| 输入框 / 电脑打字 | `mech/keyboard`（写 dur） | `mech/typewriter-01/02`（写 dur） | `mech/keyboard` |
| 手写字逐笔出现 | `mech/pen-writing`（写 dur） | `mech/pen-writing` | — |
| 英文手写、签名 | `mech/chalk-scribble` | `mech/chalk-scribble` | — |
| 荧光笔刷出、手绘圈、划线 | `mech/chalk-line` | `mech/chalk-line` | — |
| 齿轮咬合、卡进格子、锁定 | `mech/gear-lock`、`mech/gear-02` | `mech/gear-bike` | — |
| 抽风乱抖、蓄力 | `mech/windup` | — | `mech/windup` |
| 按钮 / 开关 | `click/button`、`click/mouse-*` | `click/switch-old`、`click/switch-0*` | `click/switch-0*` |
| 倒计时、时间流逝 | `mech/second-tick`、`mech/watch-tick`（写 dur） | `mech/pendulum`（写 dur） | `mech/watch-tick` |

## 底噪（整段铺，必须写 dur）

| 段落 | 用 |
|---|---|
| 回忆、老照片、家庭录像 | `camera/super8-run-*`、`camera/bolex-run-*`、`texture/old-film`、`texture/film-projector` |
| 复古录像、倒带 | `camera/vhs-cassette`（单声）+ `texture/tv-static` |
| 户外、清晨、轻松 | `ambience/birds-a/b`、`ambience/leaves-a/b` |
| 安静的一下 | `ambience/water-drop` |
| 石沉大海、白费 | `ambience/splash` |

## 情绪梗（综艺性格才用，全片不超过一成）

| 时刻 | 用 |
|---|---|
| 懵了、问号脸 | `comic/huh`、`comic/question-ping` |
| 调皮、自嘲 | `comic/tongue-out` |
| 国风 / 日系亮相 | `comic/opera-a/b`、`comic/jp-yoo`、`hit/gong`、`hit/jp-tsuzumi*` |
