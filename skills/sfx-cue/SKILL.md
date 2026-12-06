---
name: sfx-cue
description: 「音效卡点」：喂鱼常用的 218 个短视频音效（转场气流、点击旋钮、纸张翻页、快门胶片机、界面提示、强调重音、镜头动作、打字书写、钱、综艺搞笑、质感底噪、环境声）+ 按画面事件自动对点的工具。每个音效都标好了用在什么画面、截哪一段、提前多少秒起播（whoosh 让峰值落在切点上）、默认音量；同一个音效连用会自动换一声；写一张卡点表（秒 + 音效 id），就能体检（太密、叠太多、重复）、混出一条音效轨给剪映/PR/达芬奇，或者直接生成 Remotion 的音效组件。当用户说「配音效」「加音效」「音效卡点」「这里配什么音效」「转场音效」「whoosh」「给这条视频/这个包装加声音」「做一条音效轨」「音效太吵/太密/对不上」「找一个翻页/快门/打勾/砸字的声音」，或者在做口播包装、B-roll 可视化、切片、讲解片需要音效时使用。不管 BGM 选曲和人声响度，也不做音乐节拍卡点。
---

# sfx-cue · 音效卡点

> 作者：喂鱼（sakuraoxo）· https://github.com/sakuraoxo-clio/weiyu-sfx-cue · 代码与文档 CC BY-NC-SA 4.0，音效版权归原作者（见 NOTICE.md）

一句话：**声音跟着画面里「动的东西」走**。先找画面事件，再按对应表挑声音，写成卡点表，脚本负责截段、提前量、音量、轮换和混音。

## 文件

| 位置 | 内容 |
|---|---|
| `CATALOG.md` | 全部音效一览（id、听感、用在哪），挑声音先看这里 |
| `catalog.json` | 机器读的同一份表：每个音效的截取段 `from/to`、提前量 `lead`、默认音量 `gain`、多声文件的每一声 |
| `references/recipes.md` | **画面事件 → 音效对应表**（干净 / 复古胶片 / 综艺三种声音性格各一列） |
| `references/rules.md` | 配音效的规矩：密度、叠加、电平、禁忌 |
| `references/integrations.md` | 接剪映、PR、达芬奇、Remotion、只有成片时怎么做 |
| `scripts/sfx.py` | 工具（只要 Python 3.8+ 和 ffmpeg） |
| `examples/cues.example.json` | 卡点表示例 |

脚本路径下面写成 `S=<本 skill 目录>/scripts/sfx.py`。

## 流程

1. **定声音性格**（一个片子主用一种，别乱混）：
   - 干净（现代、科技、测评、知识讲解）→ 主要用 `pack: hq` 的音效
   - 复古胶片（回忆、人物故事、档案风、纸感）→ `retro-film` 的 woosh/swish/旋钮/胶片机
   - 综艺（轻松、吐槽、日系/国风梗）→ `zimu` 的噔噔、小鼓、嗯？？、戏曲
   用户点名了风格包（比如 grain-broll、behind-word），先按那个包自己的音效表来，本库补缺。
2. **列画面事件**：从分镜、Remotion 的 scenes、剪映时间线或逐字稿里找「有东西动」的时刻——入场、落下、甩镜、推镜、数字跳、打勾打叉、大字砸下、截图出现、打字。没有画面动作的地方不配声音（口播本身不需要音效）。
3. **挑声音**：查 `references/recipes.md`，或 `python3 $S find 落下`、`find 转场 低沉`。想听一整类：`python3 $S audition whoosh/retro-thump`（生成试听带并打印每个在第几秒）。
4. **写卡点表** `cues.json`：
   ```json
   {"cues": [
     {"t": 2.4, "id": "paper/slap", "note": "截图落下"},
     {"t": 9.0, "id": "whoosh/retro-thump-03", "note": "甩到下一段"},
     {"t": 12.0, "id": "mech/keyboard", "dur": 1.6, "note": "输入框打字"}
   ]}
   ```
   `t` 是**画面事件的秒数**，不是起播时间：脚本按 `lead` 自动提前（whoosh 的峰值对准切点，快门/落下的起音对准落点）。可选 `take`（第几声）、`gain`（乘）、`db`（加减分贝）、`dur`（连续动作和底噪要截多长）。
5. **体检**：`python3 $S check cues.json`——找不到的 id、同一时刻叠超过 3 个、同一个单声音效 3 秒内连用、10 秒内超过 10 个、综艺类超过一成、底噪没写长度。有 ⚠ 就改到没有。
6. **出声**（按用户在用什么，详见 `references/integrations.md`）：
   - Remotion：`python3 $S remotion cues.json --project <工程>` → 拷音效进 `public/sfx/`，生成 `src/sfx/cues.ts` 和 `SfxTrack.tsx`，主合成里放 `<SfxTrack />`。
   - 剪映 / PR / 达芬奇：`python3 $S mix cues.json --out 音效.wav --duration <片长>`，把这条 wav 放在时间线 0 秒。
   - 只有成片：`python3 $S mix cues.json --out 音效.wav --video 成片.mp4 --out-video 成片_音效.mp4`（画面不重编码）。
7. **自查再交**：脚本会报音效轨峰值（目标 −10～−16 dB）。交付时给用户一张「秒 / 画面 / 音效」的表，方便他说「第几秒那个换掉」。改卡点只改 `cues.json` 再重跑，别手改生成的文件。

## 加自己的音效

`python3 $S add 我的音效.wav --id hit/my-boom --zh 我的咚 --use "大字砸下"`：自动测峰值、起音、提前量、默认音量，拷进 `sounds/` 并写进 `catalog.json`。一个文件里有好几声的，手动在 `catalog.json` 里把 `takes` 拆开。CATALOG.md 会自动更新；手改过 `catalog.json` 就跑 `python3 $S catalog-md`。

## 禁忌

- 「复古网点印刷」已从库里删掉（作者不再用）。图片「生成出来」用 `camera/shutter-digital` 或 `ui/pop`。
- 严肃话题（事故、悼念、疾病、丑闻）不用 `comic/` 和 `hit/dengdeng-*` 这类搞笑声。
- `texture/`、`ambience/` 是底噪，只铺在整段回忆/复古/户外段，必须写 `dur`，音量压在人声下面。
- 画面删了，对应的音效一起删。
