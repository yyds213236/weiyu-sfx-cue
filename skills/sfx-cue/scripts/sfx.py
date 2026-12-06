#!/usr/bin/env python3
"""sfx-cue：喂鱼常用音效库 + 卡点工具。只依赖 Python 3.8+ 和 ffmpeg。

  sfx.py list [--cat 类别] [--mode one|takes|loop|bed]   列出音效
  sfx.py find 关键词...                                   按「画面事件/中文名/id」搜
  sfx.py show <id>                                       看一个音效的截取段、提前量、音量
  sfx.py play <id> [--take N]                            本机试听（ffplay）
  sfx.py audition <类别或id前缀> [--out 试听.wav]          把一类音效串成一条试听带，打印每个在第几秒
  sfx.py check cues.json                                 卡点表体检（太密、叠太多、重复、找不到 id）
  sfx.py mix cues.json --out 音效.wav [--duration 秒]     按卡点表混出一条音效轨（给剪映 / PR / 达芬奇）
            [--video 原片.mp4 --out-video 成片.mp4]       顺便把音效混进原片
  sfx.py remotion cues.json --project <Remotion 工程>     拷用到的音效进 public/sfx，生成 src/sfx/cues.ts
  sfx.py catalog-md                                      手改 catalog.json 后重新生成 CATALOG.md
  sfx.py add <音频文件> --id 类别/名字 --zh 中文名 --use 用在 [--mode one]   把自己的音效加进库

cues.json：{"cues": [{"t": 3.2, "id": "whoosh/retro-thump-03", "note": "章节1"}, ...]}
  t = 画面事件发生的秒数（不是音效起播时间；脚本会按 lead 自动提前，让峰值落在 t 上）
  可选：take（第几声，默认同一 id 连用时自动轮换）、gain（在库里默认音量上再乘）、db（再加减分贝）、
        dur（loop/bed 类要截多长）
"""
import argparse, json, math, os, shutil, struct, subprocess, sys

HOME = os.environ.get("SFX_CUE_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(HOME, "catalog.json")
SR = 48000


def load():
    with open(CATALOG, encoding="utf-8") as f:
        c = json.load(f)
    c["by_id"] = {s["id"]: s for s in c["sounds"]}
    return c


def die(msg):
    print("✗ " + msg, file=sys.stderr)
    sys.exit(1)


def get(c, sid):
    if sid in c["by_id"]:
        return c["by_id"][sid]
    near = [s["id"] for s in c["sounds"] if sid.split("/")[-1] in s["id"]][:8]
    die(f"找不到音效 {sid}" + (f"，是不是：{', '.join(near)}" if near else "；用 sfx.py find 搜一下"))


def path_of(s):
    return os.path.join(HOME, s["file"])


def fmt(s):
    t = s["takes"][0]
    extra = f" ×{len(s['takes'])}声" if len(s["takes"]) > 1 else ""
    return f"{s['id']:<34} {s['zh']:<16} {s.get('feel', ''):<6} {s['mode']:<5}{extra:<6} 长{t['to'] - t['from']:.2f}s  ▸ {s['use']}"


# ---------------- 查 ----------------
def cmd_list(a):
    c = load()
    cats = c["categories"]
    for cat in cats:
        if a.cat and cat != a.cat:
            continue
        rows = [s for s in c["sounds"] if s["cat"] == cat and (not a.mode or s["mode"] == a.mode)]
        if not rows:
            continue
        print(f"\n## {cat} · {cats[cat]['zh']}（{len(rows)}）")
        for s in rows:
            print("  " + fmt(s))


def cmd_find(a):
    c = load()
    words = [w.lower() for w in a.words]
    scored = []
    for s in c["sounds"]:
        hay = {"id": s["id"].lower(), "zh": (s["zh"] + s.get("feel", "")).lower(), "use": s["use"].lower(),
               "cat": c["categories"][s["cat"]]["zh"]}
        sc = 0
        for w in words:
            sc += 3 * (w in hay["use"]) + 3 * (w in hay["zh"]) + 2 * (w in hay["id"]) + 1 * (w in hay["cat"])
        if sc:
            scored.append((sc, s))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    if not scored:
        die("没搜到。试试画面动作（落下/滑入/转场/砸/打勾/翻页/快门/打字/数字/钱/故障）或类别名")
    groups = {}
    for sc, s in scored:  # 同一类、同一用途的一组（如 17 个旋钮）只占一行
        groups.setdefault((s["cat"], s["use"]), []).append(s)
    for g in list(groups.values())[: a.n]:
        line = fmt(g[0])
        if len(g) > 1:
            line += f"\n{'':<34} └ 同组还有 {len(g) - 1} 个：{g[1]['id']} … {g[-1]['id']}（轮换着用）"
        print(line)


def cmd_show(a):
    c = load()
    s = get(c, a.id)
    print(json.dumps(s, ensure_ascii=False, indent=1))
    print("文件：", path_of(s))


def cmd_play(a):
    c = load()
    s = get(c, a.id)
    t = s["takes"][min(a.take, len(s["takes"]) - 1)]
    if shutil.which("ffplay"):
        subprocess.run(["ffplay", "-v", "error", "-nodisp", "-autoexit", "-ss", str(t["from"]),
                        "-t", str(t["to"] - t["from"]), "-af", f"volume={t['gain']}", path_of(s)])
    elif shutil.which("afplay"):
        subprocess.run(["afplay", path_of(s)])
    else:
        die("没有 ffplay/afplay，用 audition 导出试听带")


# ---------------- 卡点表 ----------------
def load_cues(p):
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    cues = d["cues"] if isinstance(d, dict) else d
    return sorted(cues, key=lambda q: q["t"])


def resolve(c, cues, strict=True):
    """给每个 cue 算出：文件、截取段、起播时间、音量。同一 id 连用时自动轮换 take。"""
    used = {}
    out = []
    for q in cues:
        s = c["by_id"].get(q["id"])
        if not s:
            if strict:
                get(c, q["id"])
            out.append({"cue": q, "missing": True})
            continue
        n = len(s["takes"])
        k = q.get("take")
        if k is None:
            k = used.get(s["id"], -1) + 1
        used[s["id"]] = k
        tk = s["takes"][k % n]
        a0 = tk["from"]
        a1 = tk["to"]
        if q.get("dur"):
            a1 = min(a0 + float(q["dur"]), s["dur"])
        g = tk["gain"] * float(q.get("gain", 1.0)) * 10 ** (float(q.get("db", 0)) / 20)
        start = float(q["t"]) - tk["lead"]
        out.append({"cue": q, "s": s, "file": path_of(s), "from": a0, "to": a1, "start": start,
                    "gain": g, "lead": tk["lead"], "take": k % n})
    return out


def cmd_check(a):
    c = load()
    cues = load_cues(a.cues)
    r = resolve(c, cues, strict=False)
    warn = []
    for x in r:
        if x.get("missing"):
            warn.append(f"{x['cue']['t']:7.2f}s  找不到 {x['cue']['id']}")
    ok = [x for x in r if not x.get("missing")]
    for x in ok:
        if x["start"] < -0.05:
            warn.append(f"{x['cue']['t']:7.2f}s  {x['s']['id']} 提前量 {x['lead']:.2f}s，起播会被截到 0 秒")
        if x["s"]["mode"] in ("bed", "loop") and not x["cue"].get("dur"):
            warn.append(f"{x['cue']['t']:7.2f}s  {x['s']['id']} 是{('底噪' if x['s']['mode'] == 'bed' else '连续动作')}，没写 dur 会整段放 {x['to'] - x['from']:.1f}s")
    # 同时响太多：看起播后 0.25s 的「头」
    for i, x in enumerate(ok):
        same = [y for y in ok if abs(y["start"] - x["start"]) < 0.15]
        if len(same) > 3 and x is same[0]:
            warn.append(f"{x['cue']['t']:7.2f}s  同一时刻叠了 {len(same)} 个音效（最多 3 个）")
    # 同一个 id 3 秒内连用
    last = {}
    for x in ok:
        sid = x["s"]["id"]
        if sid in last and x["cue"]["t"] - last[sid] < 3 and len(x["s"]["takes"]) == 1 and x["s"]["cat"] not in ("click",):
            warn.append(f"{x['cue']['t']:7.2f}s  {sid} 3 秒内连用，换同类另一个（sfx.py find）")
        last[sid] = x["cue"]["t"]
    # 密度：任意 10 秒窗口
    ts = [x["cue"]["t"] for x in ok if x["s"]["mode"] != "bed"]
    for i, t in enumerate(ts):
        n = sum(1 for u in ts[i:] if u - t < 10)
        if n > a.max_per_10s:
            warn.append(f"{t:7.2f}s  起 10 秒里有 {n} 个音效（上限 {a.max_per_10s}），删掉不在动作上的")
            break
    # 搞笑类太多
    comic = [x for x in ok if x["s"]["cat"] == "comic"]
    if len(comic) > max(2, len(ok) // 10):
        warn.append(f"综艺搞笑类用了 {len(comic)} 次，超过一成会显得廉价")
    cats = {}
    for x in ok:
        cats[x["s"]["cat"]] = cats.get(x["s"]["cat"], 0) + 1
    span = (ts[-1] - ts[0]) if len(ts) > 1 else 0
    print(f"共 {len(r)} 个卡点，跨 {span:.1f}s，平均 {span / max(1, len(ts) - 1):.1f}s 一个；按类：" +
          "、".join(f"{k} {v}" for k, v in sorted(cats.items(), key=lambda kv: -kv[1])))
    if warn:
        print("\n".join("⚠ " + w for w in warn))
        sys.exit(2 if a.strict else 0)
    print("✓ 没发现问题")


def build_filter(r, duration=None):
    files = sorted({x["file"] for x in r})
    idx = {f: i for i, f in enumerate(files)}
    uses = {f: [x for x in r if x["file"] == f] for f in files}
    parts = []
    labels = []
    for f in files:
        n = len(uses[f])
        if n > 1:
            parts.append(f"[{idx[f]}:a]asplit={n}" + "".join(f"[s{idx[f]}_{j}]" for j in range(n)))
    k = 0
    for f in files:
        for j, x in enumerate(uses[f]):
            src = f"[s{idx[f]}_{j}]" if len(uses[f]) > 1 else f"[{idx[f]}:a]"
            ln = max(0.02, x["to"] - x["from"])
            start = max(0.0, x["start"])
            skip = max(0.0, -x["start"])  # 起播在 0 之前：从后面截
            a0 = x["from"] + min(skip, ln - 0.02)
            ln2 = x["to"] - a0
            bed = x["s"]["mode"] in ("bed", "loop")
            fi = min(0.3, ln2 / 4) if x["s"]["mode"] == "bed" else 0.004
            fo = min(0.5 if bed else 0.03, ln2 / 3)
            ms = int(round(start * 1000))
            parts.append(
                f"{src}atrim=start={a0:.4f}:end={x['to']:.4f},asetpts=PTS-STARTPTS,"
                f"aformat=sample_fmts=fltp:sample_rates={SR}:channel_layouts=stereo,"
                f"afade=t=in:d={fi:.3f},afade=t=out:st={max(0, ln2 - fo):.4f}:d={fo:.4f},"
                f"volume={x['gain']:.4f},adelay={ms}:all=1[c{k}]")
            labels.append(f"[c{k}]")
            k += 1
    tail = "alimiter=limit=0.891:level=false"
    if duration:
        tail = f"apad=whole_dur={duration},atrim=end={duration}," + tail
    parts.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0:duration=longest,{tail}[out]")
    return files, ";".join(parts)


def media_duration(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True).stdout.strip()
    return float(o) if o else None


def has_audio(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    return bool(o)


def cmd_mix(a):
    c = load()
    r = resolve(c, load_cues(a.cues))
    if a.sfx_db:
        for x in r:
            x["gain"] *= 10 ** (a.sfx_db / 20)
    dur = a.duration or (media_duration(a.video) if a.video else None)
    files, fg = build_filter(r, dur)
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for f in files:
        cmd += ["-i", f]
    script = a.out + ".filter.txt"
    with open(script, "w", encoding="utf-8") as fh:
        fh.write(fg)
    cmd += ["-filter_complex_script", script, "-map", "[out]", "-ar", str(SR), "-c:a", "pcm_s24le", a.out]
    subprocess.run(cmd, check=True)
    os.remove(script)
    print(f"✓ 音效轨 {a.out}（{len(r)} 个卡点）")
    if a.video:
        ov = a.out_video or os.path.splitext(a.video)[0] + "_sfx.mp4"
        if has_audio(a.video):
            fc = "[0:a]aresample=48000[v];[v][1:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.891:level=false[a]"
            cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", a.out, "-filter_complex", fc,
                   "-map", "0:v", "-map", "[a]"]
        else:
            cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", a.out, "-map", "0:v", "-map", "1:a", "-shortest"]
        cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "320k", ov]
        subprocess.run(cmd, check=True)
        print(f"✓ 已混进原片 {ov}（画面直接拷贝，没重新编码）")
    peak = subprocess.run(["ffmpeg", "-i", a.out, "-af", "volumedetect", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    for line in peak.splitlines():
        if "max_volume" in line:
            print("  音效轨峰值：" + line.split("max_volume:")[1].strip() + "（目标 -10～-16 dB）")


def cmd_audition(a):
    c = load()
    rows = [s for s in c["sounds"] if s["cat"] == a.which or s["id"].startswith(a.which)]
    if not rows:
        die("没有这一类，类别有：" + "、".join(c["categories"]))
    t = 0.5
    cues = []
    print("秒数   id")
    for s in rows:
        tk = s["takes"][0]
        ln = min(tk["to"] - tk["from"], a.max_len)
        cues.append({"t": t + tk["lead"], "id": s["id"], "take": 0, "dur": ln if s["mode"] in ("bed", "loop") else None})
        print(f"{t:6.2f}  {s['id']}  {s['zh']}")
        t += ln + a.gap
    r = resolve(c, [q for q in cues])
    for x, q in zip(r, cues):
        if q["dur"]:
            x["to"] = x["from"] + q["dur"]
    files, fg = build_filter(r, t)
    out = a.out or f"试听_{a.which.replace('/', '_')}.wav"
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for f in files:
        cmd += ["-i", f]
    cmd += ["-filter_complex", fg, "-map", "[out]", out]
    subprocess.run(cmd, check=True)
    print(f"✓ 试听带 {out}（{t:.1f}s）")


# ---------------- Remotion ----------------
REMOTION_TSX = '''import React from "react";
import { Sequence, staticFile, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { SFX_CUES } from "./cues";

/** sfx-cue 生成的音效轨。改卡点请改 cues.json 再跑 sfx.py remotion，别手改 cues.ts。 */
export const SfxTrack: React.FC<{ gain?: number }> = ({ gain = 1 }) => {
  const { fps } = useVideoConfig();
  return (
    <>
      {SFX_CUES.map((c, i) => {
        const start = Math.max(0, Math.round(c.start * fps));
        const frames = Math.max(2, Math.round((c.to - c.from) * fps));
        const fi = Math.max(1, c.fadeIn * fps);
        const fo = Math.max(1, Math.min(c.fadeOut * fps, frames / 3));
        return (
          <Sequence key={i} from={start} durationInFrames={frames} layout="none" name={`sfx ${c.id} @${c.t}`}>
            <Audio
              src={staticFile(c.src)}
              trimBefore={Math.round(c.from * fps)}
              trimAfter={Math.round(c.to * fps) + 1}
              volume={(f) => gain * c.volume * Math.min(1, c.fadeIn ? f / fi : 1, (frames - f) / fo)}
            />
          </Sequence>
        );
      })}
    </>
  );
};
'''


def cmd_remotion(a):
    c = load()
    r = resolve(c, load_cues(a.cues))
    pub = os.path.join(a.project, "public", "sfx")
    srcdir = os.path.join(a.project, "src", "sfx")
    os.makedirs(pub, exist_ok=True)
    os.makedirs(srcdir, exist_ok=True)
    rows = []
    for x in r:
        name = x["s"]["id"].replace("/", "-") + os.path.splitext(x["file"])[1]
        dst = os.path.join(pub, name)
        if not os.path.exists(dst):
            shutil.copy2(x["file"], dst)
        rows.append({"t": x["cue"]["t"], "id": x["s"]["id"], "src": f"sfx/{name}", "start": round(x["start"], 4),
                     "from": round(x["from"], 4), "to": round(x["to"], 4), "volume": round(x["gain"], 4),
                     "fadeIn": 0.3 if x["s"]["mode"] == "bed" else 0, "fadeOut": 0.5 if x["s"]["mode"] in ("bed", "loop") else 0.1})
    with open(os.path.join(srcdir, "cues.ts"), "w", encoding="utf-8") as f:
        f.write("// 由 sfx-cue 生成（sfx.py remotion），别手改\n")
        f.write("export type SfxCue = { t: number; id: string; src: string; start: number; from: number; to: number; volume: number; fadeIn: number; fadeOut: number };\n")
        f.write("export const SFX_CUES: SfxCue[] = " + json.dumps(rows, ensure_ascii=False, indent=1) + ";\n")
    tsx = os.path.join(srcdir, "SfxTrack.tsx")
    if not os.path.exists(tsx):
        with open(tsx, "w", encoding="utf-8") as f:
            f.write(REMOTION_TSX)
    print(f"✓ {len(rows)} 个卡点 → {srcdir}/cues.ts；音效拷到 {pub}")
    print('  在主合成里加：import { SfxTrack } from "./sfx/SfxTrack";  <SfxTrack />')
    print("  需要 @remotion/media：npx remotion add @remotion/media")


# ---------------- 加自己的音效 ----------------
def analyze(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    n = len(raw) // 4
    x = struct.unpack(f"<{n}f", raw[: n * 4])
    win = 240
    env = [max(abs(v) for v in x[i:i + win]) for i in range(0, n - win, win)] or [0]
    pk = max(env) + 1e-9
    act = [i for i, v in enumerate(env) if v > pk * 0.01]
    on, end = act[0] * win / SR, (act[-1] + 1) * win / SR
    pi = env.index(max(env))
    att = next(i for i, v in enumerate(env) if v > pk * 0.25)
    return n / SR, 20 * math.log10(pk), on, end, pi * win / SR, att * win / SR


def write_catalog_md():
    c = load()
    PACK = {"hq": "干净", "retro-film": "复古胶片", "zimu": "综艺", "mine": "自己加的"}
    MODE = {"one": "单声", "takes": "多声轮换", "loop": "连续动作", "bed": "底噪"}
    L = ["# 音效总表", "", f"共 {len(c['sounds'])} 个。id 就是调用名；「多声」= 一个文件里有好几声，连用同一个 id 会自动轮换。",
         "试听一整类：`python3 scripts/sfx.py audition <类别>`。本表由 `sfx.py catalog-md` 生成，别手改。", ""]
    for cat, meta in c["categories"].items():
        rows = [s for s in c["sounds"] if s["cat"] == cat]
        if not rows: continue
        L += [f"## {cat} · {meta['zh']}（{len(rows)}）", "", "| id | 名字 | 质感 | 听感 | 类型 | 长 | 用在 |", "|---|---|---|---|---|---|---|"]
        last = None
        for s in rows:
            t = s["takes"][0]
            n = f"{MODE[s['mode']]}" + (f" ×{len(s['takes'])}" if len(s["takes"]) > 1 else "")
            use = s["use"] if s["use"] != last else "〃"; last = s["use"]
            L.append(f"| `{s['id']}` | {s['zh']} | {PACK.get(s['pack'], s['pack'])} | {s.get('feel','')} | {n} | {t['to']-t['from']:.1f}s | {use} |")
        L.append("")
    with open(os.path.join(HOME, "CATALOG.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("✓ CATALOG.md 已更新")


def cmd_add(a):
    c = load()
    if a.id in c["by_id"]:
        die(f"{a.id} 已存在")
    cat = a.id.split("/")[0]
    if cat not in c["categories"]:
        die("类别只能是：" + "、".join(c["categories"]))
    dur, pdb, on, end, pt, att = analyze(a.file)
    lead = (pt if cat == "whoosh" else att) - max(0, on - 0.01)
    gain = min(1.0, 10 ** ((c["categories"][cat]["target_peak_db"] - pdb) / 20))
    ext = os.path.splitext(a.file)[1].lower()
    rel = os.path.join("sounds", cat, a.id.split("/")[1] + ext)
    os.makedirs(os.path.dirname(os.path.join(HOME, rel)), exist_ok=True)
    shutil.copy2(a.file, os.path.join(HOME, rel))
    s = {"id": a.id, "zh": a.zh, "cat": cat, "mode": a.mode, "use": a.use, "pack": "mine", "file": rel,
         "dur": round(dur, 3), "takes": [{"from": round(max(0, on - 0.01), 3), "to": round(min(dur, end + 0.08), 3),
                                          "lead": round(max(0, lead), 3), "peak_db": round(pdb, 1), "gain": round(gain, 3)}],
         "source_name": os.path.basename(a.file)}
    raw = json.load(open(CATALOG, encoding="utf-8"))
    raw["sounds"].append(s)
    with open(CATALOG, "w", encoding="utf-8") as f:
        json.dump(raw, f, ensure_ascii=False, indent=1)
    print("✓ 已加入：" + fmt(s))
    write_catalog_md()
    print("  多声文件（一个文件里好几声）请手动在 catalog.json 里把 takes 拆开，再跑 sfx.py catalog-md。")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("list"); p.add_argument("--cat"); p.add_argument("--mode"); p.set_defaults(f=cmd_list)
    p = sp.add_parser("find"); p.add_argument("words", nargs="+"); p.add_argument("-n", type=int, default=12); p.set_defaults(f=cmd_find)
    p = sp.add_parser("show"); p.add_argument("id"); p.set_defaults(f=cmd_show)
    p = sp.add_parser("play"); p.add_argument("id"); p.add_argument("--take", type=int, default=0); p.set_defaults(f=cmd_play)
    p = sp.add_parser("audition"); p.add_argument("which"); p.add_argument("--out"); p.add_argument("--gap", type=float, default=0.5)
    p.add_argument("--max-len", type=float, default=3.0); p.set_defaults(f=cmd_audition)
    p = sp.add_parser("check"); p.add_argument("cues"); p.add_argument("--max-per-10s", type=int, default=10)
    p.add_argument("--strict", action="store_true"); p.set_defaults(f=cmd_check)
    p = sp.add_parser("mix"); p.add_argument("cues"); p.add_argument("--out", required=True); p.add_argument("--duration", type=float)
    p.add_argument("--video"); p.add_argument("--out-video"); p.add_argument("--sfx-db", type=float, default=0); p.set_defaults(f=cmd_mix)
    p = sp.add_parser("remotion"); p.add_argument("cues"); p.add_argument("--project", required=True); p.set_defaults(f=cmd_remotion)
    p = sp.add_parser("add"); p.add_argument("file"); p.add_argument("--id", required=True); p.add_argument("--zh", required=True)
    p.add_argument("--use", required=True); p.add_argument("--mode", default="one", choices=["one", "takes", "loop", "bed"]); p.set_defaults(f=cmd_add)
    p = sp.add_parser("catalog-md"); p.set_defaults(f=lambda a: write_catalog_md())
    a = ap.parse_args()
    if not shutil.which("ffmpeg") and a.cmd not in ("list", "find", "show", "catalog-md"):
        die("需要 ffmpeg（macOS: brew install ffmpeg；Windows: winget install ffmpeg）")
    a.f(a)


if __name__ == "__main__":
    main()
