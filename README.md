# sfx-cue · 音效卡点

> 作者：**喂鱼**（sakuraoxo）· 代码与文档 **个人免费使用 · 禁止商用** · [CC BY-NC-SA 4.0](LICENSE) · 音效版权归原作者，见 [NOTICE](NOTICE.md)

我做口播包装、直播切片、讲解片时常用的 **218 个音效**，整理成一个 AI 能直接调用的 skill。

每个音效都标好了：**用在什么画面**、截哪一段（有的文件里好几声连在一起）、**提前多少秒起播**（whoosh 要让最响的那一下落在切点上）、默认多大声。你（或 AI）只需要写一张「第几秒 + 哪个音效」的卡点表，剩下的交给脚本：

- 体检：太密、同一时刻叠太多、同一个声音连用、综艺梗用太多，都会报出来
- 出声：混成一条音效轨给剪映 / PR / 达芬奇，或直接混进成片，或生成 Remotion 音效组件
- 自动轮换：同一个多声音效连用，自动换下一声，不会每次都一模一样

## 适合

- 口播视频做可视化包装：截图落下、标签弹出、大字砸下、数字滚动、甩镜转场
- 直播切片、访谈切片的轻包装
- 纯 B-roll 的知识讲解、测评排行、人物故事
- 复古 / 档案 / 纸感风格：胶片机底噪、旋钮、老相机快门、翻报纸
- 轻松综艺向：噔噔、日本小鼓、嗯？？、戏曲锣鼓

不管：BGM 选曲、人声响度、音乐节拍卡点、电影级拟音。

## 交给 AI 的话

```text
请装这个音效 skill：https://github.com/sakuraoxo-clio/weiyu-sfx-cue
克隆后运行 ./setup.sh，然后给这条视频配音效：<视频或工程路径>
```

装好以后不用再提仓库，直接说「给这条视频配音效」「这里配个转场声」「做一条音效轨」「找个翻页的声音」，Claude Code / Codex 会自己调用 `sfx-cue`。

## 安装

```bash
git clone https://github.com/sakuraoxo-clio/weiyu-sfx-cue.git
cd weiyu-sfx-cue
./setup.sh          # 检查 Python 3.8+、ffmpeg，把 skill 链接到 ~/.claude/skills 和 ~/.codex/skills
```

只需要 Python 3 和 ffmpeg，不用装任何 Python 包。

## 库里有什么

| 类别 | 中文 | 数量 | 例子 |
|---|---|---|---|
| `whoosh` | 转场气流 | 75 | 甩镜、章节转场、字卡滑入 |
| `click` | 点击开关旋钮 | 35 | 旋钮、鼠标、开关、复古咔哒 |
| `paper` | 纸张翻页 | 18 | 落下、滑入、翻页、报纸、翻书 |
| `camera` | 快门与胶片机 | 19 | 快门、Super8/Bolex 胶片机、VHS |
| `ui` | 界面提示 | 17 | 弹出、打勾、对错、手机提示、切换 |
| `hit` | 强调重音 | 15 | 低音咚、噔噔、日本小鼓、锣、悬疑 |
| `motion` | 镜头动作 | 5 | 推拉、平移、数字滚动、综艺上升、转盘 |
| `mech` | 机械打字书写 | 14 | 打字机、键盘、写字、粉笔、齿轮、钟摆 |
| `money` | 钱 | 3 | 金钱强调、收银机、金币 |
| `comic` | 综艺搞笑 | 6 | 嗯？？、问号、吐舌头、戏曲、唷哦 |
| `texture` | 质感底噪 | 5 | 老电影、放映机、雪花、故障、电流 |
| `ambience` | 环境声 | 6 | 鸟叫、树叶、水滴、落水 |

完整清单（每个音效的 id、听感、用在哪）：[`skills/sfx-cue/CATALOG.md`](skills/sfx-cue/CATALOG.md)
画面事件 → 音效的对应表：[`references/recipes.md`](skills/sfx-cue/references/recipes.md)

三种「声音性格」，一个片子主用一种：

- **干净**（现代、科技、测评、知识）：纸张四件套（slap / slide / snap / unfurl）、低音咚、UI 阳性、科技嘟
- **复古胶片**（回忆、人物、档案、纸感）：46 个复古 woosh、18 个 swish、17 个旋钮、Super8 / Bolex 胶片机
- **综艺**（轻松、吐槽、日系 / 国风）：噔噔、日本小鼓、锣、戏曲、嗯？？

## 手动用

```bash
S=skills/sfx-cue/scripts/sfx.py
python3 $S find 落下                 # 按画面动作搜
python3 $S audition whoosh/retro-thump   # 把一组串成试听带
python3 $S check cues.json           # 体检卡点表
python3 $S mix cues.json --out 音效.wav --duration 60                        # 剪映 / PR 用
python3 $S mix cues.json --out 音效.wav --video 成片.mp4                       # 直接混进成片
python3 $S remotion cues.json --project ./my-video                          # Remotion 用
python3 $S add 我的音效.wav --id hit/my-boom --zh 我的咚 --use "大字砸下"      # 加自己的
```

卡点表 `cues.json`：

```json
{"cues": [
  {"t": 2.4, "id": "paper/slap", "note": "截图落下"},
  {"t": 9.0, "id": "whoosh/retro-thump-03", "note": "甩到下一段"},
  {"t": 12.0, "id": "mech/keyboard", "dur": 1.6, "note": "输入框打字"}
]}
```

`t` 写**画面事件发生的秒数**，不用自己算提前量。示例见 [`examples/cues.example.json`](skills/sfx-cue/examples/cues.example.json)。

## 作者

| | |
|---|---|
| 作者 | 喂鱼（sakuraoxo），AI+IP 操盘手 |
| 抖音 | 喂鱼AI+IP操盘手（抖音号 `sakura_oLo`）· 喂鱼（抖音号 `83913440`） |
| B 站 | 喂鱼oxo |
| GitHub | [@sakuraoxo-clio](https://github.com/sakuraoxo-clio) |
| 剪辑工作流 skill | [weiyu-vibevideo-skills](https://github.com/sakuraoxo-clio/weiyu-vibevideo-skills)（人后大字 + 圆窗关系图） |
| 个人说明书 | [喂鱼的个人说明书&宝藏库](https://sakuraoxo.feishu.cn/wiki/W3nJwDyznigDBGknGacco1SbnWe) |

教程和交流群入口：[AI做剪辑/视频/动效入门参考](https://sakuraoxo.feishu.cn/wiki/FQzywxxCviXQQGkJzHAch6mFnBc) · [AI视频剪辑素材](https://sakuraoxo.feishu.cn/wiki/L4Jdwvh9GiWSdQkdJ27c2Mz9nLW)

用这套 skill 做的视频或二次开发，请保留署名「喂鱼（sakuraoxo）」和本仓库链接。

## 授权

- 代码、文档、分类和标注：CC BY-NC-SA 4.0，个人免费，商用请先联系作者。
- 音频文件：权利归原作者，只为配合本 skill 做片随仓库提供，**请勿单独提取再分发或售卖**；成片商用前请自行确认授权。权利人希望删除的，请提 issue。详见 [NOTICE](NOTICE.md)。
