#!/usr/bin/env python3
"""维护者用：把喂鱼三个音效文件夹整理成 skills/sfx-cue/sounds + catalog.json。
需要 numpy + ffmpeg。用法：python3 tools/build_catalog.py <喂鱼音效目录>"""
import sys, os, re, json, shutil, subprocess
import numpy as np

SRC = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(REPO, "skills", "sfx-cue")
SND = os.path.join(SK, "sounds")

CATS = {  # 类别: (中文, 目标峰值 dBFS)
  "whoosh": ("转场气流", -12), "click": ("点击开关旋钮", -13), "paper": ("纸张翻页", -11),
  "camera": ("快门与胶片机", -12), "ui": ("界面提示", -13), "hit": ("强调重音", -9),
  "motion": ("镜头动作", -17), "mech": ("机械打字书写", -14), "money": ("钱", -11),
  "comic": ("综艺搞笑", -11), "texture": ("质感底噪", -22), "ambience": ("环境声", -22),
}
PACKS = {"高质量音效": "hq", "复古胶片音效": "retro-film", "子牧专用音效": "zimu"}
SKIP = {"高质量音效/复古网点印刷.wav": "作者禁用", "子牧专用音效/切换音效.mp3": "与 切换/切换音效3 重复",
        "子牧专用音效/翻书音效/翻页.mp3": "与 翻书音效/036c88… 重复"}

# 手工表：源文件 → (id, 中文名, 模式, 用在)
# 模式 one=单声  takes=一个文件里好几声，可轮换  loop=连续动作（打字）按时长截  bed=长底噪/氛围
M = {
 "高质量音效/Cam通信相机数码拍照快门04.mp3": ("camera/shutter-digital","数码快门","takes","截图、拍照、定格（几张连拍时轮换 take）"),
 "高质量音效/SFX002_轮转音效_Wheel_FX.wav": ("motion/wheel-spin","轮转","one","数字滚动、转盘、里程表"),
 "高质量音效/SFX009_金钱强调音_Money_hit.wav": ("money/money-hit","金钱强调音","one","金额/收入数字砸出来"),
 "高质量音效/SFX012_齿轮_Bike_Wheel.wav": ("mech/gear-bike","自行车齿轮","one","机械转动、流程开始转"),
 "高质量音效/SFX015_按钮按动_Button.wav": ("click/button","按钮按动","one","按下按钮、开关、确认"),
 "高质量音效/SFX018_VHS磁带_VHS_Cassette.wav": ("camera/vhs-cassette","VHS 磁带","one","回忆段开场、倒带、复古录像"),
 "高质量音效/SFX019_深沉呼啸转场_Deep_Whoosh.wav": ("whoosh/deep-whoosh","深沉呼啸转场","one","章节大转场、推镜"),
 "高质量音效/SFX021_Mapal_短脉冲_Mapal.wav": ("hit/pulse-short","短脉冲","one","科技感小强调、信号、标记出现"),
 "高质量音效/Type打字机打字机酿造年份打字.mp3": ("mech/typewriter-01","打字机（慢）","loop","打字机逐字出现"),
 "高质量音效/Type通信打字机打字机复古打字.mp3": ("mech/typewriter-02","打字机（快）","loop","打字机逐字出现"),
 "高质量音效/UI滑动解锁打开侧滑音效.mp3": ("ui/slide-unlock","滑动解锁","one","面板/卡片侧滑进来"),
 "高质量音效/UI界面消息弹出音效素材.mp3": ("ui/pop","消息弹出","one","标签、胶囊短词、气泡弹出"),
 "高质量音效/Whoosh.mp3": ("whoosh/whoosh-a","Whoosh A","one","画面切换、图层拉开"),
 "高质量音效/Whoosh_1.mp3": ("whoosh/whoosh-b","Whoosh B","one","画面切换（和 A 轮换）"),
 "高质量音效/trading_nation-transition-coat-121423.mp3": ("whoosh/transition-coat","衣料甩动转场","one","柔一点的转场、布料感甩镜"),
 "高质量音效/universfield-swoosh-027-454865.mp3": ("whoosh/swoosh-clean","干净 swoosh","one","干净的甩镜、大位移"),
 "高质量音效/一次呼.wav": ("whoosh/hu-once","一次呼","one","人物缩放、形态切换"),
 "高质量音效/任务游戏界面点击型.wav": ("click/game-click","游戏点击","one","打叉、编号、格子逐个出现"),
 "高质量音效/低音咚.mp3": ("hit/boom-low","低音咚","one","关键判词大字砸下、一组褪色"),
 "高质量音效/其他粉笔画画-YS070521.wav": ("mech/chalk-scribble","粉笔画画","one","英文手写、签名、涂鸦"),
 "高质量音效/动画转场.wav": ("whoosh/anim-trans","动画转场","one","章节卡出现"),
 "高质量音效/单本分页.wav": ("paper/book-split","单本分页（很响）","takes","单张大图落位、白牌出现"),
 "高质量音效/复古相机快门.wav": ("camera/shutter-retro","复古相机快门","takes","定格、清零"),
 "高质量音效/平移.wav": ("motion/pan","平移","one","镜头横移、竖扫、滚动条"),
 "高质量音效/快吹.wav": ("whoosh/blow-fast","快吹","one","圆窗/画中画进出、小位移"),
 "高质量音效/快速上发条音效动画音效UI交互游戏音效.mp3": ("mech/windup","快速上发条","takes","抽风乱抖、蓄力"),
 "高质量音效/手机UI阳性01.mp3": ("ui/positive-01","手机 UI 阳性 1","takes","打勾、对的"),
 "高质量音效/手机UI阳性02.mp3": ("ui/positive-02","手机 UI 阳性 2","takes","打勾、对的"),
 "高质量音效/手机UI阳性03.mp3": ("ui/positive-03","手机 UI 阳性 3","takes","打勾、对的"),
 "高质量音效/收银机.mp3": ("money/cash-register","收银机","one","赚钱、金币、积分"),
 "高质量音效/放大缩小.wav": ("motion/zoom","放大缩小","one","镜头推近/拉远"),
 "高质量音效/旧相机快门点击型.wav": ("camera/shutter-old","旧相机快门","one","放大镜、照片入场"),
 "高质量音效/相机快门点击.wav": ("camera/shutter-click","相机快门","one","放大镜、照片入场"),
 "高质量音效/相机快门硬点击型.wav": ("camera/shutter-hard","硬快门","one","定格、清零"),
 "高质量音效/粉笔线声音.wav": ("mech/chalk-line","粉笔线","one","荧光笔刷出、手绘圈、划线"),
 "高质量音效/纸张_回正轻拍_snap.wav": ("paper/snap","纸张回正轻拍","one","盖章、卡片回正"),
 "高质量音效/纸张_拍下落位_slap.wav": ("paper/slap","纸张拍下落位","one","卡片/截图落下"),
 "高质量音效/纸张_揭角展开_unfurl.wav": ("paper/unfurl","纸张揭角展开","one","展开、揭开"),
 "高质量音效/纸张_滑入摩擦_slide.wav": ("paper/slide","纸张滑入","one","纸张滑入、荧光笔条"),
 "高质量音效/纸杂志翻页.wav": ("paper/magazine-flip","杂志翻页","takes","一组图入场、图片落档"),
 "高质量音效/综艺上升.mp3": ("motion/variety-rise","综艺上升","one","数字往上涨、抬高、站起来"),
 "高质量音效/翻页.wav": ("paper/page-turn","翻页","one","单张图入场、抽卡翻牌"),
 "高质量音效/翻页单页.wav": ("paper/page-single","翻页单页","one","单张图入场"),
 "高质量音效/高科技UI鼠标滑动嘟的音效素材.mp3": ("ui/tech-beep","科技嘟","one","小数字飘出（-20）、扫描"),
 "高质量音效/齿轮2.mp3": ("mech/gear-02","齿轮","one","机械、咬合"),
 "高质量音效/齿轮金属锁声音-.wav": ("mech/gear-lock","齿轮金属锁","one","卡进格子、锁定"),
 "高质量音效/齿轮金属锁声音..wav": ("mech/gear-lock-b","齿轮金属锁 B","one","卡进格子（和 A 轮换）"),
 "子牧专用音效/lol问号音效.mp3": ("comic/question-ping","游戏问号","one","？？问号表情、懵了"),
 "子牧专用音效/写字声音.mp3": ("mech/pen-writing","写字","loop","手写字逐笔出现"),
 "子牧专用音效/叮~.mp3": ("ui/ding","叮~","one","灵光一现、重点出现"),
 "子牧专用音效/叶子.mp3": ("ambience/leaves-a","叶子沙沙 A","bed","户外、自然氛围"),
 "子牧专用音效/树叶.mp3": ("ambience/leaves-b","树叶沙沙 B","bed","户外、自然氛围"),
 "子牧专用音效/呼呼呼.mp3": ("whoosh/huhuhu","呼呼呼","takes","连续甩动、快速切换"),
 "子牧专用音效/嗖.mp3": ("whoosh/sou","嗖","one","东西飞走、快速出画"),
 "子牧专用音效/轻快的嗖.mp3": ("whoosh/sou-light","轻快的嗖","takes","小元素飞入飞出"),
 "子牧专用音效/嗯？？.mp3": ("comic/huh","嗯？？","one","疑问、反问、不对劲"),
 "子牧专用音效/噔噔2.mp3": ("hit/dengdeng-02","噔噔 2","one","揭晓、登场"),
 "子牧专用音效/蹬蹬1.mp3": ("hit/dengdeng-01","噔噔 1（很响）","one","揭晓、登场"),
 "子牧专用音效/屏幕故障.mp3": ("texture/screen-glitch","屏幕故障","takes","故障转场、画面出错"),
 "子牧专用音效/恶搞吐舌头.mp3": ("comic/tongue-out","恶搞吐舌头","one","调皮、搞怪、自嘲"),
 "子牧专用音效/悬疑开场.mp3": ("hit/suspense-sting","悬疑开场","one","悬念、反转前一秒"),
 "子牧专用音效/手表滴答声.mp3": ("mech/watch-tick","手表滴答","bed","倒计时、等待、时间流逝"),
 "子牧专用音效/拍打.wav": ("hit/slap-hand","拍打","one","拍桌、敲黑板、打脸"),
 "子牧专用音效/掉到水里.mp3": ("ambience/splash","掉进水里","one","落水、石沉大海、白费"),
 "子牧专用音效/木鱼声.mp3": ("hit/muyu","木鱼","one","一下一下点重点、佛系"),
 "子牧专用音效/机械键盘打字_791.mp3": ("mech/keyboard","机械键盘","loop","电脑打字、输入框出字"),
 "子牧专用音效/正确.mp3": ("ui/correct","正确","one","答对、打勾"),
 "子牧专用音效/错误.mp3": ("ui/wrong","错误","one","答错、打叉"),
 "子牧专用音效/水滴声.mp3": ("ambience/water-drop","水滴","one","安静的一下、一滴一滴"),
 "子牧专用音效/电影.mp3": ("texture/film-projector","放映机","bed","老电影段、回忆"),
 "子牧专用音效/老电影.mp3": ("texture/old-film","老电影底噪","bed","老电影段、黑白回忆"),
 "子牧专用音效/电流声.mp3": ("texture/electric-buzz","电流声","one","通电、故障、危险"),
 "子牧专用音效/电视雪花点.wav": ("texture/tv-static","电视雪花","bed","切台、信号断了"),
 "子牧专用音效/秒针声音.mp3": ("mech/second-tick","秒针","one","一秒一下的计时"),
 "子牧专用音效/老式开关翻转.mp3": ("click/switch-old","老式开关翻转","takes","拨开关、开灯关灯"),
 "子牧专用音效/视频开头滴声-1.mp3": ("ui/intro-beep","开头滴声","one","视频第一帧、提示开始"),
 "子牧专用音效/转盘游戏.mp3": ("motion/roulette","转盘游戏","bed","抽奖、转盘、随机选择"),
 "子牧专用音效/金币掉落.mp3": ("money/coin-drop","金币掉落","one","金币、收益到账"),
 "子牧专用音效/钟摆.mp3": ("mech/pendulum","钟摆","bed","时间流逝、等待、犹豫"),
 "子牧专用音效/鸟叫.mp3": ("ambience/birds-a","鸟叫 A","bed","清晨、户外、轻松"),
 "子牧专用音效/鸟叫2.mp3": ("ambience/birds-b","鸟叫 B","bed","清晨、户外、轻松"),
 "子牧专用音效/鼓声.mp3": ("hit/drum","鼓声","one","登场、宣布、重点"),
 "子牧专用音效/鼠标点击.mp3": ("click/mouse-01","鼠标点击 1","one","点按钮、点链接、选中"),
 "子牧专用音效/鼠标点击2.mp3": ("click/mouse-02","鼠标点击 2","one","双击、点按钮"),
 "子牧专用音效/翻书音效/02731d0ecdc2a10a13e2320ce1cfd0d5.mp3": ("paper/book-flip-a","翻书（多声）A","takes","连续翻资料、一页一页"),
 "子牧专用音效/翻书音效/036c88da1f14b8385c5c8a5dc432f2b6.mp3": ("paper/book-flip-b","翻书（多声）B","takes","连续翻资料、一页一页"),
 "子牧专用音效/翻书音效/02cb79d3dd9c0a5e8b52bac43338ec6d.mp3": ("paper/book-flip-single","翻书一页","one","翻到下一页"),
 "子牧专用音效/翻书音效/e83dd6472ad263196007e95644063d86.mp3": ("paper/book-riffle-long","长段翻书","bed","快速翻一整本、找资料"),
 "子牧专用音效/切换/切换音效1.mp3": ("ui/switch-01","切换 1","one","选项切换、页签切换"),
 "子牧专用音效/切换/切换音效2.mp3": ("ui/switch-02","切换 2","one","选项切换、页签切换"),
 "子牧专用音效/切换/切换音效3.mp3": ("ui/switch-03","切换 3","one","选项切换、页签切换"),
 "子牧专用音效/中式/戏曲.mp3": ("comic/opera-a","戏曲锣鼓 A","takes","国风登场、搞笑亮相"),
 "子牧专用音效/中式/戏曲2.mp3": ("comic/opera-b","戏曲锣鼓 B","takes","国风登场、搞笑亮相"),
 "子牧专用音效/中式/锣.mp3": ("hit/gong","锣","one","开场、宣布、国风重点"),
 "子牧专用音效/日系/日本唷哦.mp3": ("comic/jp-yoo","日本 唷哦","one","日系综艺亮相"),
 "子牧专用音效/日系/日本小鼓(2).mp3": ("hit/jp-tsuzumi","日本小鼓","one","日系强调、亮相"),
 "子牧专用音效/日系/日本小鼓(2快).mp3": ("hit/jp-tsuzumi-fast","日本小鼓（快）","one","日系强调、亮相"),
 "子牧专用音效/日系/日本小鼓咚音效 -  - 2021-09-18 08-48-52.mp3": ("hit/jp-tsuzumi-don","日本小鼓 咚","one","日系强调"),
 "子牧专用音效/日系/日系噔噔1.mp3": ("hit/jp-dengdeng-01","日系噔噔 1","one","日系揭晓"),
 "子牧专用音效/日系/日系噔噔2.mp3": ("hit/jp-dengdeng-02","日系噔噔 2（很响）","one","日系揭晓"),
 "子牧专用音效/日系/日系强调1.mp3": ("hit/jp-emphasis","日系强调","one","日系综艺重点字"),
 "子牧专用音效/手机提示音/手机提示音1.mp3": ("ui/phone-notify","手机提示音","one","消息来了、通知"),
 "子牧专用音效/手机提示音/app store下载提示音.m4a": ("ui/appstore-done","App Store 下载完成","one","下载/安装完成"),
 "子牧专用音效/手机提示音/ios发消息.mp3": ("ui/ios-send","iOS 发消息","one","聊天气泡发出"),
 "子牧专用音效/手机提示音/完成提示音.wav": ("ui/done","完成提示音","takes","任务完成、进度到 100%"),
 "子牧专用音效/开关/开关1.mp3": ("click/switch-01","开关 1","one","开关、开灯"),
 "子牧专用音效/开关/开关2.mp3": ("click/switch-02","开关 2","one","开关、开灯"),
 "子牧专用音效/开关/开关3.mp3": ("click/switch-03","开关 3","one","开关、开灯"),
}
for i, n in enumerate(["一","二","三","四","五","六"], 1):
  M[f"子牧专用音效/翻页/报纸{n}.mp3"] = (f"paper/newspaper-0{i}", f"翻报纸 {i}", "one", "报纸/新闻截图入场、翻到下一版")

def retro(rel):
  folder, f = rel.split("/")[1], os.path.splitext(os.path.basename(rel))[0].strip()
  if folder == "Woosh Sounds":
    m = re.match(r"(Big|Bump|Soft|Thump)?Woosh(\d*)$", f)
    if m:
      kind, n = (m.group(1) or "").lower(), m.group(2) or "1"
      pre = f"retro-{kind}-" if kind else "retro-"
      use = {"big":"章节大转场","bump":"转场带一下落点","soft":"轻转场、字卡滑入","thump":"转场+落点（甩进来砸住）","":"复古转场、甩镜"}[kind]
      return (f"whoosh/{pre}{int(n):02d}", f"复古 {m.group(1) or ''}Woosh {int(n)}".replace("  "," "), "one", use)
    if f.lower().startswith("wooshdeep"):
      n = re.sub(r"\D", "", f) or "1"
      return (f"whoosh/retro-deep-{int(n):02d}", f"复古深沉 Woosh {n}", "one", "章节大转场、推镜")
    return {"DBLWoosh": ("whoosh/retro-double","复古双段 Woosh","one","来回两下的甩镜"),
            "RumbleWoosh": ("whoosh/retro-rumble","复古低频 Woosh","one","沉重的大转场"),
            "WooshFast": ("whoosh/retro-fast","复古快 Woosh","one","快速小位移")}[f]
  if folder == "Swish Sounds":
    if f == "SwishClick": return ("whoosh/swish-click","Swish 带咔哒","one","甩进来卡住")
    m = re.match(r"SwishDino(\d*)$", f)
    if m: n = m.group(1) or "1"; return (f"whoosh/swish-heavy-{int(n):02d}", f"重 Swish {n}", "one", "大物件甩过、重转场")
    n = re.sub(r"\D", "", f); return (f"whoosh/swish-{int(n):02d}", f"Swish {int(n)}", "one", "细的划过、文字扫入")
  if folder == "Ticks & Clicks":
    n = int(re.sub(r"\D", "", f) or 1)
    if f.lower().startswith("dial"): return (f"click/dial-{n:02d}", f"旋钮 {n}", "one", "拨旋钮、档位切换、数字一格一格变")
    return (f"click/retro-click-{n:02d}", f"复古咔哒 {n}", "one", "胶片机咔哒、定格、小元素出现")
  if folder == "Camera Sounds":
    t = {"BolexRun01":("camera/bolex-run-01","Bolex 胶片机运转 1（长）","bed"),"BolexRun02":("camera/bolex-run-02","Bolex 胶片机运转 2（长）","bed"),
         "BolexRun03":("camera/bolex-run-03","Bolex 胶片机运转 3","one"),"ScoopicRun01":("camera/scoopic-run-01","Scoopic 胶片机运转 1","bed"),
         "ScoopicRun02":("camera/scoopic-run-02","Scoopic 胶片机运转 2","bed"),"Super8Camera01":("camera/super8-run-01","Super8 运转 1","bed"),
         "Super8Camera02":("camera/super8-run-02","Super8 运转 2","bed"),"Super8Camera03":("camera/super8-run-03","Super8 运转 3","bed"),
         "Super8Handle":("camera/super8-crank","Super8 摇柄","takes"),"Super8ZoomIn":("camera/super8-zoom-in","Super8 变焦推近","bed"),
         "Super8ZoomOut":("camera/super8-zoom-out","Super8 变焦拉远","bed"),"UnderwaterCamera":("camera/underwater-01","水下相机 1","one"),
         "UnderwaterCamera2":("camera/underwater-02","水下相机 2","one")}[f]
    use = {"bed":"复古胶片段底噪、回忆、家庭录像感","takes":"摇一下、上胶片","one":"胶片机启动/停下"}[t[2]]
    if "zoom" in t[0]: use = "镜头慢推/慢拉（复古）"
    if "underwater" in t[0]: use = "闷一点的快门、隔着一层的定格"
    return (*t, use)
  raise KeyError(rel)

def analyze(p):
  raw = subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","48000","-f","f32le","-"],capture_output=True).stdout
  x = np.frombuffer(raw, dtype=np.float32); sr = 48000; win = 240
  a = np.abs(x); pk = float(a.max()) + 1e-9
  n = len(a)//win; env = a[:n*win].reshape(n, win).max(1); t = lambda i: i*win/sr
  act = np.nonzero(env > pk*10**(-40/20))[0]; on, end = t(act[0]), t(act[-1]+1)
  loud = env > pk*10**(-30/20); segs=[]; s=None; last=-10**9
  for i, v in enumerate(loud):
    if not v: continue
    if s is None or t(i-last) > 0.25:
      if s is not None: segs.append([t(s), t(last+1)])
      s = i
    last = i
  if s is not None: segs.append([t(s), t(last+1)])
  # 把每段尾巴延长到 -40dB 的衰减处（不越过下一段）
  out = []
  for k, (a0, a1) in enumerate(segs):
    lim = segs[k+1][0]-0.02 if k+1 < len(segs) else len(x)/sr
    i = int(a1*sr/win)
    while i < n and t(i) < lim and env[i] > pk*10**(-40/20): i += 1
    out.append([max(0.0, a0-0.01), min(lim, t(i))])
  return x, sr, pk, on, end, out

def feel(x, sr, a, b):
  """原始听感量：频谱重心 Hz、峰后衰减到 -20dB 用时（10ms 平滑包络）。分档在最后按类别三等分。"""
  seg = x[int(a*sr):int(b*sr)]
  if len(seg) < 960: return [0.0, 0.0]
  sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); fr = np.fft.rfftfreq(len(seg), 1/sr)
  cen = float((sp*fr).sum() / (sp.sum()+1e-9))
  w = 480; n = len(seg)//w; env = np.sqrt((seg[:n*w].reshape(n, w)**2).mean(1))
  pi = int(np.argmax(env)); after = env[pi:]; below = np.nonzero(after < env[pi]*0.1)[0]
  dec = (below[0] if len(below) else len(after)) * w / sr
  return [round(cen), round(float(dec), 3)]

def seg_stats(x, sr, a, b):
  s = x[int(a*sr):int(b*sr)]; env = np.abs(s)
  pk = float(env.max())+1e-9; pt = float(np.argmax(env))/sr
  att = float(np.argmax(env > pk*10**(-12/20)))/sr
  return 20*np.log10(pk), pt, att

if os.path.exists(SND): shutil.rmtree(SND)
cat_list = []; seen = set(); skipped = []
for pack_dir, pack in PACKS.items():
  for dp, _, fs in os.walk(os.path.join(SRC, pack_dir)):
    for f in sorted(fs):
      if not f.lower().endswith((".wav",".mp3",".m4a")): continue
      p = os.path.join(dp, f); rel = os.path.relpath(p, SRC)
      if rel in SKIP: skipped.append((rel, SKIP[rel])); continue
      sid, zh, mode, use = M[rel] if rel in M else retro(rel)
      assert sid not in seen, sid; seen.add(sid)
      cat = sid.split("/")[0]; ext = os.path.splitext(f)[1].lower()
      x, sr, pk, on, end, segs = analyze(p)
      if mode in ("one",): segs_use = [[max(0, on-0.01), end]] if len(segs) <= 1 else [[segs[0][0], end if len(segs)==1 else segs[0][1]]]
      if mode == "one" and len(segs) > 1: segs_use = [[max(0, on-0.01), end]]
      if mode == "takes": segs_use = segs[:12]
      if mode in ("loop", "bed"): segs_use = [[max(0, on-0.01), end]]
      takes = []; dur = len(x)/sr
      segs_use = [[a0, min(a1+0.08, segs_use[k+1][0]-0.02 if k+1 < len(segs_use) else dur)] for k, (a0, a1) in enumerate(segs_use)]
      for a0, a1 in segs_use:
        pdb, pt, att = seg_stats(x, sr, a0, a1)
        lead = pt if cat == "whoosh" else att
        target = CATS[cat][1]
        gain = float(min(1.0, 10**((target - pdb)/20)))
        takes.append({"from": round(a0,3), "to": round(a1,3), "lead": round(min(lead, a1-a0),3), "peak_db": round(float(pdb),1), "gain": round(gain,3)})
      dst = os.path.join(SND, cat, sid.split("/")[1] + ext)
      os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(p, dst)
      cat_list.append({"id": sid, "zh": zh, "cat": cat, "mode": mode, "use": use, "pack": pack,
                       "file": os.path.relpath(dst, SK), "dur": round(len(x)/sr,3), "feel": feel(x, sr, *segs_use[0]), "takes": takes,
                       "source_name": rel.split("/",1)[1]})
cat_list.sort(key=lambda r: (list(CATS).index(r["cat"]), r["id"]))
for cat in CATS:  # 按类别三等分：低沉/中频/明亮，干脆/适中/拖尾
  rows = [r for r in cat_list if r["cat"] == cat]
  cs = sorted(r["feel"][0] for r in rows); ds = sorted(r["feel"][1] for r in rows)
  q = lambda v, a: 0 if v <= a[len(a)//3] else (2 if v > a[(2*len(a))//3] else 1)
  for r in rows:
    c0, d0 = r["feel"]
    r["feel"] = ["低沉","中频","明亮"][q(c0, cs)] + "·" + ["干脆","适中","拖尾"][q(d0, ds)] if len(rows) >= 3 else ""
    r["spectral_centroid_hz"], r["decay_s"] = c0, d0
json.dump({"version": 1, "categories": {k: {"zh": v[0], "target_peak_db": v[1]} for k, v in CATS.items()},
           "sounds": cat_list}, open(os.path.join(SK, "catalog.json"), "w"), ensure_ascii=False, indent=1)
print(len(cat_list), "sounds;", "skipped:", skipped)
