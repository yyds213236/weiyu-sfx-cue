# 接到各种剪辑方式上

`S=<本 skill 目录>/scripts/sfx.py`

## Remotion

```bash
python3 $S remotion cues.json --project <工程目录>
```

- 用到的音效拷进 `public/sfx/`（文件名是 id 把 `/` 换成 `-`）。
- 生成 `src/sfx/cues.ts`（每个卡点的起播秒、截取段、音量、淡入淡出）和 `src/sfx/SfxTrack.tsx`（已存在就不覆盖，可以自己改）。
- 主合成里 `import { SfxTrack } from "./sfx/SfxTrack";` 然后放 `<SfxTrack />`。需要 `@remotion/media`（`npx remotion add @remotion/media`）。
- 卡点和画面同源最好：把 scenes 里元素的 `at` 直接写进 cues.json，或者写个小脚本从 scenes 导出。
- 只想单独导音效：Remotion 里只放 `<SfxTrack />` 渲 wav，或者直接用下面的 `mix`。

## 剪映 / CapCut / Premiere / 达芬奇

```bash
python3 $S mix cues.json --out 音效.wav --duration <片长秒>
```

得到一条 48 kHz 立体声 wav，从 0 秒开始。导入后放在时间线最开头的一条新音轨上，和画面对齐。

- 时间线上有变速、或者音效要对的是剪辑后的时间：`t` 写**剪辑后时间线上的秒数**。
- 想在剪映里一个个微调：不用 mix，按 `check` 打印的表手动拖。`sfx.py show <id>` 会告诉你截哪一段（`from/to`）、提前多少（`lead`）。

## 只有成片

```bash
python3 $S mix cues.json --out 音效.wav --video 成片.mp4 --out-video 成片_音效.mp4
```

画面直接拷贝不重编码；原片人声和音效混合后过 −1 dB 限幅，AAC 320k。

## 从逐字稿 / 字幕找时间

没有分镜时，用字幕时间粗定：大字砸下对那个词的起始时间，转场对上一句结尾和下一句开头之间的空隙中点。之后让用户看一遍再微调。

## 给别的风格包当音效库

本库只管「哪个声音、什么时候、多响」。如果风格包自己带了一份音效表（比如 grain-broll-viz 的 `Sfx.tsx`），先按包里的来；包里缺的声音，从本库挑了用 `sfx.py show <id>` 拿到 `from/to/lead/gain` 填进去。
