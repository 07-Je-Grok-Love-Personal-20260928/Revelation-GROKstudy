# -*- coding: utf-8 -*-
"""v6 图标记忆地图：五种看法可切换；一屏图块短标题完整不截断。说明放页底，非 CCI 原文。"""
import html as H

def _esc(s):
    return H.escape(str(s), quote=True)

DEFAULT_TABS = [
    ("fit", "一屏图块", "短标题图块，尽量一屏看完"),
    ("full", "完整标题", "完整标题，可换行"),
    ("parts", "结构分组", "按本组结构着色分组"),
    ("story", "圣约脉络", "按救赎历史与圣约叙事分组"),
    ("heat", "关键词谱", "每块一个关键词与经文出处"),
]

# palette (legend keys)
C = {
    "金": "#d4af37", "红": "#e07a5f", "蓝": "#5aa9e6", "绿": "#81b29a",
    "紫": "#b794ff", "青": "#2dd4bf", "橙": "#ff9f43", "珊瑚": "#ff6b8b",
}

def _tile(t, kind, i):
    lab = t["full"] if kind == "full" else t["short"]
    href = t.get("href") or "#"
    num = t.get("num", i)
    return (
        f'<a class="icm-t icm-{kind}-t" href="{_esc(href)}" style="--c:{t["col"]};--i:{i}" '
        f'data-e="{_esc(t["emo"])}" title="{_esc(str(num)+" "+t["full"])}">'
        f'<b>{_esc(num)}</b><small>{_esc(lab)}</small></a>'
    )

def _tabs(names):
    btns = []
    for i, (key, lab, tip) in enumerate(names):
        on = " on" if i == 0 else ""
        sel = "true" if i == 0 else "false"
        btns.append(
            f'<button type="button" class="mmap-tab{on}" role="tab" data-pane="{key}" '
            f'aria-selected="{sel}" title="{_esc(tip)}">{_esc(lab)}</button>'
        )
    blind = '<button type="button" class="mmap-blind" aria-pressed="false" title="隐藏图块标题，点按单个揭晓">🙈 默记</button><button type="button" class="mmap-revall" hidden title="显示全部图块标题">👁 全部显示</button>'
    return '<div class="mmap-tabs" role="tablist" aria-label="记忆地图版本">' + "".join(btns) + blind + "</div>"

def _stats(items):
    if not items:
        return ""
    return '<div class="mmap-stats">' + "".join(
        f'<span><b>{_esc(n)}</b>{_esc(u)}</span>' for n, u in items
    ) + "</div>"

def _legend(items):
    if not items:
        return ""
    return '<span class="icm-k">' + "".join(
        f'<span style="--c:{c}"><i></i>{_esc(k)}</span>' for k, c in items
    ) + "</span>"

def _grid(tiles, kind):
    cls = "icm-fit" if kind == "fit" else "icm-full"
    return f'<div class="icm-g {cls}">' + "".join(_tile(t, kind, i + 1) for i, t in enumerate(tiles)) + "</div>"

def _bands(groups, bynum, kind_cls="icm-fit"):
    out = []
    for name, cap, col, nums in groups:
        tiles = "".join(_tile(bynum[n], "fit", i + 1) for i, n in enumerate(nums) if n in bynum)
        # temporarily recolor? keep tile's own color; band uses group color
        out.append(
            f'<div class="mmap-band" style="--c:{col}">'
            f'<h5>{_esc(name)} <small>{_esc(cap)}</small></h5>'
            f'<div class="icm-g {kind_cls}">{tiles}</div></div>'
        )
    return "".join(out)

def _heat(tiles):
    bits = []
    for t in tiles:
        ref = t.get("ref") or ""
        bits.append(
            f'<div class="mmap-kw" style="--c:{t["col"]}">'
            f'<b>{_esc(t["num"])}</b><span>{_esc(t["short"])}</span>'
            + (f'<em>{_esc(ref)}</em>' if ref else "")
            + (f'<a class="mmap-go" href="{_esc(t["href"])}" aria-label="前往">↗</a>' if t.get("href") else "")
            + "</div>"
        )
    return '<div class="mmap-kws">' + "".join(bits) + "</div>"

def render(kind, title, stats, legend, tiles, parts, story, tabs=None):
    """tiles: dict num,emo,short,full,col,href,ref. parts/story: (name, cap, col, [nums])."""
    names = tabs or DEFAULT_TABS
    bynum = {t["num"]: t for t in tiles}
    # recolor tiles in bands? keep original cat colors
    views = [
        ("fit", _grid(tiles, "fit")),
        ("full", _grid(tiles, "full")),
        ("parts", f'<div class="mmap-bands">{_bands(parts, bynum)}</div>'),
        ("story", f'<div class="mmap-bands mmap-story">{_bands(story, bynum)}</div>'),
        ("heat", _heat(tiles)),
    ]
    panes = []
    for i, (key, html) in enumerate(views):
        hid = "" if i == 0 else " hidden"
        panes.append(f'<div class="mmap-pane" data-pane="{key}" role="tabpanel"{hid}>{html}</div>')
    n = len(tiles)
    return (
        f'<div class="imap mmap-{_esc(kind)} reveal" data-mmap="{_esc(kind)}" data-n="{n}">'
        f'<div class="mmap-h"><b>{_esc(title)}</b>{_stats(stats)}{_legend(legend)}</div>'
        f'{_tabs(names)}{"".join(panes)}</div>'
    )

def _t(num, emo, short, full, col, href, ref=""):
    return dict(num=num, emo=emo, short=short, full=full, col=col, href=href, ref=ref)

# ───────────── maps
def map_index():
    from chap import ALLC, SECS
    tiles, parts, story = [], [], []
    for s, cs in SECS:
        nums = []
        for c in cs:
            tiles.append(_t(c["c"], c["ic"], c["kw"], f'第{c["c"]}章 · {c["t"]}', s["col"],
                            f'{s["pg"]}#ch{c["c"]}', c.get("kv", "")))
            nums.append(c["c"])
        parts.append((s["n"], f'{s["t"]} · 启 {s["r"]}', s["col"], nums))
    for t0 in tiles:
        if t0["num"]==15 and len(t0["short"])>5:
            t0["short"]="摩西的歌"
    story = [
        ("应许的影儿", "教会在灯台中间", SECS[0][0]["col"], [1, 2, 3]),
        ("宝座揭开历史", "印与号：受苦与警告", SECS[1][0]["col"], [4, 5, 6, 7, 8, 9, 10, 11]),
        ("幕后的争战", "龙与兽，碗倾倒", SECS[3][0]["col"], [12, 13, 14, 15, 16]),
        ("约的完成", "巴比伦倒了，神与人同住", SECS[5][0]["col"], [17, 18, 19, 20, 21, 22]),
    ]
    # fix story colors using section colors already
    story[1] = ("宝座揭开历史", "印与号：受苦与警告", SECS[1][0]["col"], [4, 5, 6, 7, 8, 9, 10, 11])
    story[2] = ("幕后的争战", "龙与兽，碗倾倒", SECS[3][0]["col"], [12, 13, 14, 15, 16])
    return render("ch22", "图标记忆地图 · 启示录 22 章",
                  [("22", "章"), ("7", "段异象"), ("404", "节"), ("1", "位羔羊")],
                  [(s["n"], s["col"]) for s, _ in SECS],
                  tiles, parts, story,
                  [("fit", "一屏图块", "22 章钥字，一屏看完"),
                   ("full", "完整标题", "章题全称，可换行"),
                   ("parts", "七段结构", "渐进平行的七段异象"),
                   ("story", "圣约脉络", "从灯台到新天新地"),
                   ("heat", "关键词谱", "钥字与钥节")])

def map_pages():
    pages = [
        ("1", "📖", "启示录", "启示录：圣经与圣约全景", C["金"], "index.html", "启1:1", "总览"),
        ("2", "🗺️", "历史地图", "背景·时间·地图", C["金"], "history.html", "启1:9", "总览"),
        ("3", "🧩", "结构解经", "结构·解经方法", C["金"], "structure.html", "启1:19", "总览"),
        ("4", "🕯️", "七教会", "七教会（1–3章）", C["橙"], "churches.html", "启1:20", "逐章"),
        ("5", "📯", "印与号", "印与号（4–11章）", C["橙"], "seals.html", "启5:1", "逐章"),
        ("6", "🐉", "大争战", "大争战（12–16章）", C["橙"], "conflict.html", "启12:1", "逐章"),
        ("7", "👑", "新天新地", "得胜与新天地（17–22章）", C["橙"], "victory.html", "启21:1", "逐章"),
        ("8", "🔥", "核心专题", "敬拜·殉道·旧约互文·终末伦理", C["红"], "topics.html", "启4:8", "专题"),
        ("9", "⚖️", "十大教义", "教义·信条对照", C["绿"], "doctrine.html", "启1:4", "认信"),
        ("10", "🕊️", "三大信经", "三大普世信经", C["绿"], "creeds.html", "启4:8", "认信"),
        ("11", "📘", "三项信条", "三项联合信条", C["绿"], "forms.html", "启1:5", "认信"),
        ("12", "🧠", "记忆自测", "记忆·术语·自测", C["紫"], "memory.html", "启1:3", "巩固"),
        ("13", "🎬", "视频讲解", "视频讲解与动画", C["紫"], "videos.html", "启1:3", "巩固"),
        ("14", "🧭", "学习导览", "学习导览与地图", C["蓝"], "guide.html", "启1:1", "导览"),
        ("15", "📚", "来源校验", "来源与校验", C["蓝"], "sources.html", "启22:18", "导览"),
    ]
    tiles = [_t(n, e, s, f, c, h, r) for n, e, s, f, c, h, r, _ in pages]
    parts = [
        ("全景与背景（1–3）", "圣经圣约·历史地图·解经方法", C["金"], ["1", "2", "3"]),
        ("22 章逐章深读（4–7）", "七教会·印与号·大争战·新天地", C["橙"], ["4", "5", "6", "7"]),
        ("专题与改革宗认信（8–11）", "四大专题·十大教义·信经与信条", C["绿"], ["8", "9", "10", "11"]),
        ("巩固、影音与导览（12–15）", "记忆自测·视频·学习导览·校验", C["紫"], ["12", "13", "14", "15"]),
    ]
    story = [
        ("一、直入圣经（1–3）", "全景·历史·解经", C["金"], ["1", "2", "3"]),
        ("二、细读经文（4–7）", "1–22 章七段异象", C["橙"], ["4", "5", "6", "7"]),
        ("三、专题认信（8–11）", "神学深化与信条扎根", C["绿"], ["8", "9", "10", "11"]),
        ("四、记忆导览（12–15）", "内化背诵与溯源", C["紫"], ["12", "13", "14", "15"]),
    ]
    return render("pages", "图标记忆地图 · 全站十五页", [("15", "页"), ("22", "章"), ("7", "段"), ("4", "专题")],
                  [("全景", C["金"]), ("逐章", C["橙"]), ("专题认信", C["绿"]), ("巩固导览", C["紫"])],
                  tiles, parts, story)
def map_bible_covenant():
    acts = [
        (1, "🌍", "创造", "创造：神的天地与安息", C["金"], "#w1b", "创1:1"),
        (2, "🍎", "堕落", "堕落：咒诅与应许的后裔", C["红"], "#w1a", "创3:15"),
        (3, "🌊", "洪水", "洪水与挪亚之约", C["蓝"], "#w1b", "创9:13"),
        (4, "⭐", "亚伯拉罕", "应许之地、后裔与万国之福", C["金"], "#w3", "创12:3"),
        (5, "🚶", "出埃及", "救赎、逾越、会幕同在", C["橙"], "#w2", "出12:13"),
        (6, "👑", "大卫", "永远的宝座与君王", C["紫"], "#w3", "撒下7:16"),
        (7, "📢", "先知", "新约、被杀的仆人和新心", C["蓝"], "#w2", "耶31:31"),
        (8, "✝️", "基督", "羔羊被杀、复活、升天", C["绿"], "#w1", "启5:6"),
        (9, "⛪", "教会时代", "已然与未然：见证与争战", C["青"], "#w3", "启12:11"),
        (10, "🌅", "终幕", "神的帐幕在人间", C["绿"], "#w3", "启21:3"),
    ]
    tiles = [_t(*a) for a in acts]
    parts = [
        ("旧约应许", "创造到先知", C["金"], [1, 2, 3, 4, 5, 6, 7]),
        ("基督到来", "应验与成全", C["绿"], [8]),
        ("教会与终末", "已然未然到新创造", C["青"], [9, 10]),
    ]
    story = [
        ("创造与堕落", "约之外的咒诅，约之中的应许", C["红"], [1, 2]),
        ("族长与出埃及", "应许与救赎的记号", C["橙"], [3, 4, 5]),
        ("王国与先知", "宝座与新约的盼望", C["紫"], [6, 7]),
        ("羔羊与帐幕", "恩典之约的完成", C["绿"], [8, 9, 10]),
    ]
    return render("cov", "图标记忆地图 · 救赎历史十幕",
                  [("10", "幕"), ("1", "约"), ("首尾", "呼应"), ("终幕", "同在")],
                  [("旧约应许", C["金"]), ("基督到来", C["绿"]), ("教会与终末", C["青"])],
                  tiles, parts, story,
                  [("fit", "一屏图块", "十幕短标题"),
                   ("full", "完整标题", "每幕要点"),
                   ("parts", "结构分组", "应许 · 应验 · 完成"),
                   ("story", "圣约脉络", "从创造到帐幕"),
                   ("heat", "关键词谱", "每幕一处经文")])

def map_titles():
    rows = [
        (1, "📣", "诚实见证", "诚实作见证的", C["蓝"], "#w2c", "启1:5"),
        (2, "🌅", "首先复生", "死里首先复生的", C["绿"], "#w2c", "启1:5"),
        (3, "👑", "君王元首", "世上君王的元首", C["金"], "#w2c", "启1:5"),
        (4, "ΑΩ", "阿拉法俄梅戛", "阿拉法、俄梅戛", C["金"], "#w2c", "启1:8"),
        (5, "👤", "人子", "人子：得了权柄的那一位", C["紫"], "#w2c", "启1:13"),
        (6, "🦁", "犹大狮子", "犹大支派的狮子", C["橙"], "#w2c", "启5:5"),
        (7, "🐑", "羔羊", "被杀却站立的羔羊", C["红"], "#w2c", "启5:6"),
        (8, "⚔️", "万王之王", "万王之王、万主之主", C["金"], "#w2c", "启19:16"),
        (9, "⭐", "晨星", "明亮的晨星", C["青"], "#w2c", "启22:16"),
        (10, "🌿", "大卫的根", "大卫的根与后裔", C["绿"], "#w2c", "启22:16"),
    ]
    # ΑΩ may render poorly as emoji; use 🔤
    rows[3] = (4, "🔤", "阿拉法俄梅戛", "阿拉法、俄梅戛", C["金"], "#w2c", "启1:8")
    tiles = [_t(*a) for a in rows]
    parts = [
        ("开篇自称", "第 1 章的基督", C["蓝"], [1, 2, 3, 4, 5]),
        ("配开书卷", "第 5 章的狮子与羔羊", C["红"], [6, 7]),
        ("再来与终局", "第 19、22 章", C["金"], [8, 9, 10]),
    ]
    story = [
        ("先知", "把父的话信实传到教会", C["蓝"], [1]),
        ("祭司", "被杀的羔羊用血买了人来", C["红"], [7, 2]),
        ("君王", "宝座、铁杖与晨星", C["金"], [3, 5, 6, 8, 9, 10, 4]),
    ]
    return render("titles", "图标记忆地图 · 基督的称号",
                  [("10", "称号"), ("3", "职分"), ("1", "位"), ("旧约", "回声")],
                  [("开篇自称", C["蓝"]), ("配开书卷", C["红"]), ("再来与终局", C["金"])],
                  tiles, parts, story)

def map_history():
    from churches import CH
    tiles = []
    for i, c in enumerate(CH, 1):
        tiles.append(_t(i, c["ic"], c["n"], f'{c["n"]} · {c["en"]} · {c["today"]}', c["col"],
                        f'churches.html#c-{c["k"]}', c["ref"]))
    # add 5 context tiles
    extra = [
        (8, "🏝️", "拔摩岛", "拔摩：流放与启示的地点", C["青"], "#h3", "启1:9"),
        (9, "🦅", "多米田", "多米田与帝王崇拜", C["红"], "#h1", "启17:9"),
        (10, "🏛️", "罗马七丘", "大淫妇所坐的七座山", C["紫"], "#map-rome", "启17:9"),
        (11, "🌊", "幼发拉底", "帝国东界与第六号、第六碗", C["橙"], "#h2", "启16:12"),
        (12, "⚔️", "米吉多", "哈米吉多顿：耶斯列平原", C["珊瑚"], "#h2", "启16:16"),
    ]
    # map-rome might not exist on history; use h3 maps section
    extra[2] = (10, "🏛️", "罗马七丘", "大淫妇所坐的七座山", C["紫"], "#h3", "启17:9")
    tiles += [_t(*a) for a in extra]
    parts = [
        ("七城邮路", "亚细亚的灯台", C["金"], list(range(1, 8))),
        ("帝国处境", "拔摩、凯撒与河界", C["红"], [8, 9, 10, 11, 12]),
    ]
    story = [
        ("被放逐", "主日在拔摩看见人子", C["青"], [8]),
        ("写信给七城", "沿邮路的真实教会", C["金"], list(range(1, 8))),
        ("帝国与东界", "七丘、幼发拉底、米吉多", C["红"], [9, 10, 11, 12]),
    ]
    return render("hist", "图标记忆地图 · 历史地理",
                  [("7", "城"), ("1", "海岛"), ("1", "皇帝"), ("真实", "背景")],
                  [("七城邮路", C["金"]), ("帝国处境", C["红"])],
                  tiles, parts, story)

def map_cycles():
    from chap import SECS
    tiles = []
    for i, (s, cs) in enumerate(SECS, 1):
        chs = "、".join(str(c["c"]) for c in cs)
        tiles.append(_t(i, s["ic"], s["t"][:8] if len(s["t"]) > 10 else s["t"],
                        f'{s["n"]} · {s["t"]}（启 {s["r"]}）', s["col"],
                        f'{s["pg"]}#{s["id"]}', f'启{s["r"]}'))
        # short may truncate - user said no truncate. Keep short complete:
    # rewrite shorts with complete short labels
    shorts = ["七灯台", "宝座与七印", "七号警告", "妇人与龙", "七碗忿怒", "巴比伦倾倒", "新天新地"]
    for i, t in enumerate(tiles):
        t["short"] = shorts[i]
    parts = [
        ("看得见的争战", "教会与世界（1–11）", C["金"], [1, 2, 3]),
        ("幕后的争战", "基督与撒但（12–22）", C["紫"], [4, 5, 6, 7]),
    ]
    story = [
        ("升天的基督", "行在灯台中间", SECS[0][0]["col"], [1]),
        ("揭开书卷", "印与号走完一个教会时代", SECS[1][0]["col"], [2, 3]),
        ("龙被摔下去", "兽、碗、巴比伦", SECS[3][0]["col"], [4, 5, 6]),
        ("神与人同住", "一千年与新耶路撒冷", SECS[6][0]["col"], [7]),
    ]
    return render("cycles", "图标记忆地图 · 七段渐进平行",
                  [("7", "段异象"), ("3", "次重播终局"), ("1", "位羔羊"), ("平行", "非直线")],
                  [("看得见的争战", C["金"]), ("幕后的争战", C["紫"])],
                  tiles, parts, story,
                  [("fit", "一屏图块", "七段短标题"),
                   ("full", "完整标题", "段落全称"),
                   ("parts", "结构分组", "1–11 与 12–22"),
                   ("story", "圣约脉络", "从升天到同住"),
                   ("heat", "关键词谱", "每段范围")])

def map_sevens():
    # 印号碗 21 tiles
    seals = ["白马得胜", "红马战争", "黑马饥荒", "灰马死亡", "祭坛灵魂", "大日地震", "静默开号"]
    trumps = ["雹火烧地", "山扔在海", "茵陈苦水", "日月星暗", "无底坑蝗", "幼发拉底军", "国度成了"]
    bowls = ["恶毒的疮", "海变成血", "江河变血", "日头烤人", "国就黑暗", "河干哈米吉", "成了大震"]
    cols = [C["金"], C["蓝"], C["红"]]
    refs_s = [f"启6:{i}" for i in range(1, 8)]; refs_s[6] = "启8:1"
    refs_t = ["启8:7", "启8:8", "启8:10", "启8:12", "启9:1", "启9:13", "启11:15"]
    refs_b = [f"启16:{i}" for i in range(2, 9)]
    tiles = []
    for i, lab in enumerate(seals, 1):
        tiles.append(_t(f"印{i}", "📜", lab, f"第{i}印 · {lab}", cols[0], "seals.html#s2" if False else "#t3", refs_s[i-1]))
    # href depends on page - we'll pass later? For structure page #t3, for seals page #s2
    # Use relative: default #t3, override in caller? Build two variants or use data. I'll set href in two functions.
    for i, lab in enumerate(trumps, 1):
        tiles.append(_t(f"号{i}", "📯", lab, f"第{i}号 · {lab}", cols[1], "#t3", refs_t[i-1]))
    for i, lab in enumerate(bowls, 1):
        tiles.append(_t(f"碗{i}", "🏺", lab, f"第{i}碗 · {lab}", cols[2], "#t3", refs_b[i-1]))
    parts = [("七印", "¼：灾难起头、教会受苦", C["金"], [f"印{i}" for i in range(1, 8)]),
             ("七号", "⅓：警告，呼召悔改", C["蓝"], [f"号{i}" for i in range(1, 8)]),
             ("七碗", "全部：最后的忿怒", C["红"], [f"碗{i}" for i in range(1, 8)])]
    story = [
        ("部分审判", "印：四分之一", C["金"], [f"印{i}" for i in range(1, 8)]),
        ("警告加大", "号：三分之一，仍可悔改", C["蓝"], [f"号{i}" for i in range(1, 8)]),
        ("忿怒倾尽", "碗：「成了！」", C["红"], [f"碗{i}" for i in range(1, 8)]),
    ]
    return render("stb", "图标记忆地图 · 印 · 号 · 碗",
                  [("7", "印"), ("7", "号"), ("7", "碗"), ("1", "出埃及模式")],
                  [("七印", C["金"]), ("七号", C["蓝"]), ("七碗", C["红"])],
                  tiles, parts, story)

def retarget(html, href_map):
    """Replace href='OLD' for mmap tiles if needed — not used; we set per-page href below."""
    return html

def map_sevens_on(page):
    h = map_sevens()
    if page == "seals":
        h = h.replace('href="#t3"', 'href="#s2"')
        # bowls not on seals page — point bowl tiles to conflict
        for i in range(1, 8):
            pass
        h = h.replace('href="#s2"', 'href="#s2"', 7)  # first 7 seals stay; messy
    return _sevens(page)

def _sevens(page):
    seals = ["白马得胜", "红马战争", "黑马饥荒", "灰马死亡", "祭坛灵魂", "大日地震", "静默开号"]
    trumps = ["雹火烧地", "山扔在海", "茵陈苦水", "日月星暗", "无底坑蝗", "幼发拉底军", "国度成了"]
    bowls = ["恶毒的疮", "海变成血", "江河变血", "日头烤人", "国就黑暗", "河干哈米吉", "成了大震"]
    refs_s = ["启6:1-2", "启6:3-4", "启6:5-6", "启6:7-8", "启6:9-11", "启6:12-17", "启8:1"]
    refs_t = ["启8:7", "启8:8-9", "启8:10-11", "启8:12", "启9:1-11", "启9:13-21", "启11:15"]
    refs_b = ["启16:2", "启16:3", "启16:4-7", "启16:8-9", "启16:10-11", "启16:12-16", "启16:17-21"]
    s_chs = ["#ch6", "#ch6", "#ch6", "#ch6", "#ch6", "#ch6", "#ch8"]
    t_chs = ["#ch8", "#ch8", "#ch8", "#ch8", "#ch9", "#ch9", "#ch11"]
    b_chs = ["#ch16"] * 7
    tiles = []
    for i, lab in enumerate(seals, 1):
        h = f"#sev-{i}" if page == "structure" else (s_chs[i-1] if page == "seals" else "seals.html" + s_chs[i-1])
        tiles.append(_t(f"印{i}", "📜", lab, f"第{i}印 · {lab}", C["金"], h, refs_s[i-1]))
    for i, lab in enumerate(trumps, 1):
        h = f"#sev-{i}" if page == "structure" else (t_chs[i-1] if page == "seals" else "seals.html" + t_chs[i-1])
        tiles.append(_t(f"号{i}", "📯", lab, f"第{i}号 · {lab}", C["蓝"], h, refs_t[i-1]))
    for i, lab in enumerate(bowls, 1):
        h = f"#sev-{i}" if page == "structure" else ("conflict.html" + b_chs[i-1] if page == "seals" else b_chs[i-1])
        tiles.append(_t(f"碗{i}", "🏺", lab, f"第{i}碗 · {lab}", C["红"], h, refs_b[i-1]))
    parts = [("七印", "¼：灾难起头、教会受苦", C["金"], [f"印{i}" for i in range(1, 8)]),
             ("七号", "⅓：警告，呼召悔改", C["蓝"], [f"号{i}" for i in range(1, 8)]),
             ("七碗", "全部：最后的忿怒", C["红"], [f"碗{i}" for i in range(1, 8)])]
    story = [
        ("部分审判", "印：四分之一", C["金"], [f"印{i}" for i in range(1, 8)]),
        ("警告加大", "号：三分之一，仍可悔改", C["蓝"], [f"号{i}" for i in range(1, 8)]),
        ("忿怒倾尽", "碗：「成了！」", C["红"], [f"碗{i}" for i in range(1, 8)]),
    ]
    return render("stb", "图标记忆地图 · 印 · 号 · 碗",
                  [("7", "印"), ("7", "号"), ("7", "碗"), ("1", "出埃及模式")],
                  [("七印", C["金"]), ("七号", C["蓝"]), ("七碗", C["红"])],
                  tiles, parts, story)

def map_views():
    tiles = [
        _t(1, "⏮️", "过去派", "过去派：多已在一世纪应验", C["橙"], "#t4", "启1:1"),
        _t(2, "📜", "历史派", "历史派：贯穿整个教会史", C["金"], "#t4", "启13:1"),
        _t(3, "⏭️", "未来派", "未来派：第 4–22 章多属将来", C["红"], "#t4", "启4:1"),
        _t(4, "💡", "理想派", "理想派：永恒原则的象征", C["紫"], "#t4", "启12:9"),
        _t(5, "✅", "改革宗综合", "折衷理想派：全教会时代 + 真实终局", C["绿"], "#t4", "启1:19"),
        _t(6, "⏳", "无千禧年", "一千年 = 升天到再来的整段", C["绿"], "#t5", "启20:4"),
        _t(7, "👑", "前千禧年", "再来后有字面千年国", C["蓝"], "#t5", "启20:2"),
        _t(8, "🌍", "后千禧年", "福音使世界逐渐归主后再来", C["青"], "#t5", "启20:6"),
        _t(9, "📆", "时代论前千", "灾前被提与字面千年", C["珊瑚"], "#t5", "帖前4:17"),
    ]
    parts = [
        ("解经学派", "怎样读这部书", C["金"], [1, 2, 3, 4, 5]),
        ("千禧年观点", "怎样读第二十章", C["绿"], [6, 7, 8, 9]),
    ]
    story = [
        ("原读者", "必要快成：对七教会有意义", C["橙"], [1, 5]),
        ("整个教会时代", "象征描述争战，直到终局", C["绿"], [4, 5, 6]),
        ("一次再来", "BC 37：有形有体，随即审判", C["金"], [6]),
    ]
    return render("views", "图标记忆地图 · 解经与千禧年",
                  [("4", "学派"), ("1", "改革宗读法"), ("4", "千禧观点"), ("1", "认信倾向")],
                  [("解经学派", C["金"]), ("千禧年观点", C["绿"])],
                  tiles, parts, story)

def map_beats():
    beats = [
        (1, "📖", "听而遵守", "念、听、遵守这书上预言的", "启1:3", "#t8"),
        (2, "🕊️", "在主里死", "在主里面而死的人有福了", "启14:13", "#t8"),
        (3, "👕", "儆醒看守", "儆醒、看守衣服的", "启16:15", "#t8"),
        (4, "💍", "赴羔羊筵", "被请赴羔羊之婚筵的", "启19:9", "#t8"),
        (5, "🌅", "头一次复活", "在头一次复活有分的", "启20:6", "#t8"),
        (6, "📜", "遵守预言", "遵守这书上预言的（首尾呼应）", "启22:7", "#t8"),
        (7, "🤍", "洗净衣服", "洗净自己衣服的，得进生命树", "启22:14", "#t8"),
    ]
    tiles = [_t(n, e, s, f, C["金"] if n in (1, 6) else (C["绿"] if n in (2, 5, 7) else C["蓝"]), h, r)
             for n, e, s, f, r, h in beats]
    parts = [
        ("开篇与收尾", "听而遵守，首尾夹住全书", C["金"], [1, 6]),
        ("中间五个福", "死、儆醒、赴筵、复活、洗净", C["蓝"], [2, 3, 4, 5, 7]),
    ]
    story = [
        ("领受这书", "福气在顺从里", C["金"], [1, 6]),
        ("在争战中儆醒", "看守衣服，等候再来", C["蓝"], [3]),
        ("死而有分", "在主里死，头一次复活", C["绿"], [2, 5]),
        ("婚筵与进城", "被请、洗净、到生命树那里", C["金"], [4, 7]),
    ]
    return render("beats", "图标记忆地图 · 七个「有福了」",
                  [("7", "福"), ("2", "首尾"), ("1", "本书"), ("遵守", "不是解码")],
                  [("开篇与收尾", C["金"]), ("中间五个福", C["蓝"])],
                  tiles, parts, story)

def map_churches():
    from churches import CH
    shorts = ["起初的爱", "至死忠心", "利剑与巴兰", "持守到底", "名活实死", "开着的门", "不冷不热"]
    tiles = []
    for i, c in enumerate(CH, 1):
        tiles.append(_t(i, c["ic"], shorts[i-1], f'{c["n"]} · {c["title"]}', c["col"],
                        f'#c-{c["k"]}', c["ref"]))
    parts = [
        ("有危险 / 几乎全责备", "以弗所、老底嘉", C["红"], [1, 7]),
        ("无责备", "士每拿、非拉铁非", C["绿"], [2, 6]),
        ("混合", "别迦摩、推雅推喇、撒狄", C["橙"], [3, 4, 5]),
    ]
    story = [
        ("行在灯台中间", "人子认识每一间教会", C["金"], list(range(1, 8))),
        ("呼召悔改与持守", "有耳的就应当听", C["蓝"], [1, 3, 4, 5, 7]),
        ("应许在新天新地", "生命树、冠冕、柱子、宝座", C["绿"], list(range(1, 8))),
    ]
    return render("ch7", "图标记忆地图 · 亚细亚七教会",
                  [("7", "教会"), ("7", "封书信"), ("2", "无责备"), ("1", "灯台")],
                  [("有危险", C["红"]), ("无责备", C["绿"]), ("混合", C["橙"])],
                  tiles, parts, story)

def map_conflict():
    tiles = [
        _t(1, "👩", "妇人", "身披日头的妇人：教会与圣约子民", C["金"], "#s4", "启12:1"),
        _t(2, "👶", "男孩", "将要用铁杖辖管万国的男孩子", C["绿"], "#s4", "启12:5"),
        _t(3, "🐉", "大红龙", "古蛇，名叫魔鬼，又叫撒但", C["红"], "#s4", "启12:9"),
        _t(4, "🌊", "海兽", "海中上来的兽：仿冒的权势", C["珊瑚"], "#s4", "启13:1"),
        _t(5, "🗣️", "地兽", "地中上来的兽：假先知", C["橙"], "#s4", "启13:11"),
        _t(6, "🐏", "十四万四千", "羔羊无论往哪里去，他们都跟随", C["蓝"], "#s4", "启14:1"),
        _t(7, "👼", "三天使", "永远的福音、巴比伦倒了、拜兽的灾", C["紫"], "#s4", "启14:6"),
        _t(8, "🌾", "收割", "人子的镰刀：庄稼与葡萄", C["金"], "#s4", "启14:14"),
        _t(9, "🎶", "摩西的歌", "玻璃海边：摩西的歌、羔羊的歌", C["青"], "#s5", "启15:3"),
        _t(10, "🏺", "七碗", "神大怒的七碗倾倒", C["红"], "#s5", "启16:1"),
    ]
    parts = [
        ("第 12–14 章", "妇人、龙、两兽、收割", C["紫"], list(range(1, 9))),
        ("第 15–16 章", "玻璃海与七碗", C["红"], [9, 10]),
    ]
    story = [
        ("妇人生子", "基督升天，龙被摔下去", C["金"], [1, 2, 3]),
        ("仿冒的三一", "龙、海兽、地兽", C["红"], [3, 4, 5]),
        ("跟随羔羊", "受印的子民与三天使", C["蓝"], [6, 7]),
        ("收割与碗", "终局的审判倾倒", C["橙"], [8, 9, 10]),
    ]
    return render("war", "图标记忆地图 · 大争战 12–16 章",
                  [("2", "段异象"), ("仿冒", "三一"), ("7", "碗"), ("1", "羔羊")],
                  [("妇人与子民", C["金"]), ("龙与两兽", C["红"]), ("碗的忿怒", C["橙"])],
                  tiles, parts, story)

def map_victory():
    tiles = [
        _t(1, "🍷", "大淫妇", "骑在兽上的巴比伦", C["珊瑚"], "#s6", "启17:5"),
        _t(2, "🏚️", "倾倒了", "巴比伦大城倾倒了", C["红"], "#s6", "启18:2"),
        _t(3, "💍", "羔羊婚筵", "新妇自己预备好了", C["金"], "#s6", "启19:7"),
        _t(4, "🐎", "白马骑士", "诚信真实，万王之王", C["金"], "#s6", "启19:11"),
        _t(5, "⛓️", "一千年", "撒但被捆，圣徒与基督作王", C["紫"], "#s7", "启20:4"),
        _t(6, "⚖️", "白色大宝座", "案卷展开，按所行的受审判", C["蓝"], "#s7", "启20:12"),
        _t(7, "🔥", "火湖", "第二次的死", C["红"], "#s7", "启20:14"),
        _t(8, "🌅", "新天新地", "神的帐幕在人间", C["绿"], "#s7", "启21:3"),
        _t(9, "🏙️", "新耶路撒冷", "从神那里降下来的圣城", C["青"], "#s7", "启21:2"),
        _t(10, "🌳", "生命树", "叶子乃为医治万民", C["绿"], "#s7", "启22:2"),
        _t(11, "🙏", "我必快来", "阿们。主耶稣啊，我愿你来", C["金"], "#s7", "启22:20"),
    ]
    parts = [
        ("巴比伦与婚筵", "第 17–19 章", C["珊瑚"], [1, 2, 3, 4]),
        ("千年与审判", "第 20 章", C["紫"], [5, 6, 7]),
        ("新创造", "第 21–22 章", C["绿"], [8, 9, 10, 11]),
    ]
    story = [
        ("属世之城倒了", "淫妇与大城受审", C["红"], [1, 2]),
        ("羔羊娶新妇", "婚筵与白马再来", C["金"], [3, 4]),
        ("龙的结局", "捆绑、释放、火湖", C["紫"], [5, 6, 7]),
        ("约的公式完成", "神要与人同住", C["绿"], [8, 9, 10, 11]),
    ]
    return render("win", "图标记忆地图 · 得胜与新天新地",
                  [("6", "章"), ("2", "座城"), ("1", "婚筵"), ("1", "帐幕")],
                  [("巴比伦与婚筵", C["珊瑚"]), ("千年与审判", C["紫"]), ("新创造", C["绿"])],
                  tiles, parts, story)

def map_doctrine():
    rows = [
        (1, "👑", "神的主权", "神的主权与护理", "d1", "启4:11"),
        (2, "🐑", "基督三职", "基督：先知、祭司、君王", "d2", "启1:5"),
        (3, "⛪", "教会得胜", "受苦、作见证、得胜的教会", "d3", "启12:11"),
        (4, "🐉", "撒但与兽", "撒但、敌基督与属世权势", "d4", "启13:5"),
        (5, "🛡️", "圣徒坚忍", "圣徒的坚忍与蒙保守", "d5", "启14:12"),
        (6, "🕊️", "死后同在", "居间状态：在主里而死", "d6", "启14:13"),
        (7, "⚖️", "再来审判", "再来与最后审判", "d7", "启20:12"),
        (8, "🌅", "复活更新", "复活与新天新地", "d8", "启21:5"),
        (9, "🔥", "永刑公义", "地狱与永刑", "d9", "启20:14"),
        (10, "🙏", "愿你的国降临", "敬拜与祷告：主耶稣啊，我愿你来", "d10", "启22:20"),
    ]
    tiles = [_t(n, e, s, f, C["金"] if n in (1, 2, 10) else (C["红"] if n in (4, 9) else (C["绿"] if n in (3, 5, 6, 8) else C["蓝"])),
                f"#{h}", r) for n, e, s, f, h, r in rows]
    parts = [
        ("神与基督", "宝座与三职", C["金"], [1, 2]),
        ("教会与仇敌", "见证、坚忍、仿冒", C["绿"], [3, 4, 5]),
        ("终末四件", "死后、再来、复活、永刑", C["蓝"], [6, 7, 8, 9]),
        ("祷告的终局", "愿你的国降临", C["金"], [10]),
    ]
    story = [
        ("谁掌权", "宝座从未空过", C["金"], [1, 2]),
        ("谁在争战", "教会靠羔羊的血得胜", C["绿"], [3, 4, 5]),
        ("往哪里去", "审判、复活、同住", C["蓝"], [6, 7, 8, 9, 10]),
    ]
    return render("doc10", "图标记忆地图 · 十大教义",
                  [("10", "主题"), ("3", "项信条"), ("1", "认信"), ("安慰", "非密码")],
                  [("神与基督", C["金"]), ("教会与仇敌", C["绿"]), ("终末", C["蓝"])],
                  tiles, parts, story)

def map_creeds():
    # compact: 3 creeds as groups + 12 apostles articles
    ap = [
        (1, "🌍", "圣父创造", "我信上帝，全能的父，创造天地的主", "#c-apostles", "创1:1"),
        (2, "👑", "耶稣基督", "我信我主耶稣基督", "#c-apostles", "启1:5"),
        (3, "👶", "道成肉身", "因圣灵感孕，从童贞女马利亚所生", "#c-apostles", "启12:5"),
        (4, "✝️", "受害埋葬", "在本丢彼拉多手下受难，被钉于十字架，受死，埋葬", "#c-apostles", "启5:6"),
        (5, "🌅", "复活", "第三天从死里复活", "#c-apostles", "启1:18"),
        (6, "☁️", "升天", "升天，坐在全能父上帝的右边", "#c-apostles", "启5:6"),
        (7, "⚖️", "再来审判", "将来必从那里降临，审判活人死人", "#c-apostles", "启20:12"),
        (8, "🔥", "圣灵", "我信圣灵", "#c-apostles", "启5:6"),
        (9, "⛪", "圣而公之教会", "圣而公之教会，圣徒相通", "#c-apostles", "启21:2"),
        (10, "🕊️", "赦罪", "罪得赦免", "#c-apostles", "启1:5"),
        (11, "🌱", "身体复活", "身体复活", "#c-apostles", "启20:13"),
        (12, "♾️", "永生", "并且永生。阿们", "#c-apostles", "启22:5"),
    ]
    extra = [
        (13, "🔺", "尼西亚三一", "尼西亚信经：同质、真神、圣灵是主", "#c-nicene", "启1:8"),
        (14, "⚓", "亚他那修", "亚他那修信经：三一与二性的界线", "#c-athanasian", "启22:13"),
    ]
    tiles = [_t(n, e, s, f, C["蓝"] if n <= 12 else (C["金"] if n == 13 else C["绿"]), h, r)
             for n, e, s, f, h, r in ap + extra]
    parts = [
        ("使徒信经", "洗礼的信经 · 12 条", C["蓝"], list(range(1, 13))),
        ("尼西亚 · 亚他那修", "会议的信经与教学的信经", C["金"], [13, 14]),
    ]
    story = [
        ("圣父与创造", "天地的主", C["金"], [1]),
        ("圣子的历程", "降生、受死、复活、升天、再来", C["蓝"], [2, 3, 4, 5, 6, 7]),
        ("圣灵与教会", "相通、赦罪、复活、永生", C["绿"], [8, 9, 10, 11, 12]),
        ("大公的界线", "尼西亚与亚他那修守住正统", C["金"], [13, 14]),
    ]
    return render("creeds", "图标记忆地图 · 三大普世信经",
                  [("3", "份信经"), ("12", "条使徒"), ("1", "大公"), ("与启", "回响")],
                  [("使徒信经", C["蓝"]), ("尼西亚", C["金"]), ("亚他那修", C["绿"])],
                  tiles, parts, story)

def map_hc():
    from mmap_data import HC_SHORT, HC_EMO, HC_PART, PART_COL, HC_STORY, HC_REF
    tiles = []
    for n in range(1, 53):
        part = HC_PART[n]
        href = f"#hc-ld{n}"
        tiles.append(_t(n, HC_EMO[n], HC_SHORT[n], HC_SHORT[n], PART_COL[part], href, HC_REF[n]))
    parts = [
        ("总纲", "唯一的安慰", PART_COL["总纲"], [1]),
        ("困苦", "认识罪与愁苦", PART_COL["困苦"], [2, 3, 4]),
        ("拯救", "信经与圣礼", PART_COL["拯救"], list(range(5, 32))),
        ("感恩", "十诫与主祷文", PART_COL["感恩"], list(range(32, 53))),
    ]
    story = [(n, c, col, list(range(lo, hi + 1))) for n, c, lo, hi, col in HC_STORY]
    return render("hc", "图标记忆地图 · 海德堡 52 主日",
                  [("129", "问"), ("52", "主日"), ("3", "部分"), ("1", "安慰")],
                  [(k, PART_COL[k]) for k in ("总纲", "困苦", "拯救", "感恩")],
                  tiles, parts, story,
                  [("fit", "一屏图块", "52 个短标题图块，尽量一屏看完"),
                   ("full", "完整标题", "本站完整主日标题，可换行"),
                   ("parts", "三部结构", "总纲 · 困苦 · 拯救 · 感恩"),
                   ("story", "圣约脉络", "按要理问答的叙事顺序分组"),
                   ("heat", "关键词谱", "每主日一个完整关键词")])

def map_bc():
    from mmap_data import BC_SHORT, BC_EMO, BC_STORY, BC_COL, BC_REF
    tiles = [_t(n, BC_EMO[n], BC_SHORT[n], BC_SHORT[n], BC_COL[n], f"#bc-art{n}", BC_REF[n])
             for n in range(1, 38)]
    parts = [(n, f"第 {lo}–{hi} 条", C["蓝"], list(range(lo, hi + 1))) for n, lo, hi in [
        ("神与启示", 1, 7), ("三位一体", 8, 11), ("创造与堕落", 12, 15),
        ("拣选与基督", 16, 21), ("称义与成圣", 22, 26), ("教会与圣礼", 27, 35),
        ("政府与末日", 36, 37)]]
    # recolor parts
    pcols = [C["金"], C["蓝"], C["红"], C["绿"], C["青"], C["紫"], C["橙"]]
    parts = [(n, cap, pcols[i], nums) for i, (n, cap, _, nums) in enumerate(parts)]
    story = [(n, "", col, list(range(lo, hi + 1))) for (n, lo, hi), col in zip(
        [("神与启示", 1, 7), ("三一与创造", 8, 15), ("基督的救赎", 16, 26), ("教会直到末日", 27, 37)],
        [C["金"], C["蓝"], C["绿"], C["橙"]])]
    return render("bc", "图标记忆地图 · 比利时信条 37 条",
                  [("37", "条"), ("1", "信条"), ("末条", "审判"), ("引启", "20:12")],
                  [("神与启示", C["金"]), ("三一与创造", C["蓝"]), ("基督的救赎", C["绿"]), ("教会直到末日", C["橙"])],
                  tiles, parts, story,
                  [("fit", "一屏图块", "37 条短标题图块"),
                   ("full", "完整标题", "完整条目标题"),
                   ("parts", "七群结构", "按比利时信条原有分组"),
                   ("story", "圣约脉络", "从神与启示到末日"),
                   ("heat", "关键词谱", "每条一个关键词")])

def map_dort():
    tiles = [
        _t(1, "💎", "拣选", "第一项：神的拣选与弃绝", C["金"], "#dort-h1", "启13:8"),
        _t(2, "🩸", "救赎", "第二项：基督的死与人的救赎", C["红"], "#dort-h2", "启5:9"),
        _t(3, "💔", "败坏", "第三、四项：败坏、归正与恩典", C["橙"], "#dort-h34", "启22:17"),
        _t(4, "🛡️", "保守", "第五项：圣徒的坚守", C["绿"], "#dort-h5", "启14:12"),
        _t(5, "📜", "驳斥错谬", "每项附驳斥：守住恩典的界线", C["紫"], "#dort-full", "启16:7"),
        _t(6, "⛪", "教会确据", "基督的新妇视之为无价之宝", C["蓝"], "#f4", "启21:2"),
    ]
    parts = [
        ("五项教义", "三四项合一", C["金"], [1, 2, 3, 4]),
        ("护卫与安慰", "驳斥与确据", C["紫"], [5, 6]),
    ]
    story = [
        ("神的拣选", "救恩的源头", C["金"], [1]),
        ("羔羊的血", "有效的救赎", C["红"], [2]),
        ("恩典临到死人", "归正与不可抗拒的恩典", C["橙"], [3]),
        ("保守到底", "直走到羔羊的婚筵", C["绿"], [4, 5, 6]),
    ]
    return render("dort", "图标记忆地图 · 多特信经",
                  [("5", "项教义"), ("1", "大会"), ("1619", "年"), ("保守", "到底")],
                  [("拣选与救赎", C["金"]), ("败坏与恩典", C["橙"]), ("保守与确据", C["绿"])],
                  tiles, parts, story)

def map_forms_overview():
    tiles = [
        _t(1, "📗", "比利时信条", "37 条：我们相信——系统的告白", C["绿"], "#f1", "启20:12"),
        _t(2, "📘", "海德堡要理", "129 问、52 主日：我唯一的安慰", C["蓝"], "#f1", "启12:11"),
        _t(3, "📕", "多特信经", "五项教义：恩典与确据", C["红"], "#f1", "启14:12"),
        _t(4, "✝️", "三大信经", "大公正统：三一与基督二性", C["金"], "creeds.html", "启1:8"),
        _t(5, "⚖️", "BC 37 审判", "有形有体的再来与白色大宝座", C["橙"], "#f4", "启20:12"),
        _t(6, "❤️", "HC 52 安慰", "审判是选民的安慰", C["金"], "#r-hc52", "启19:11"),
    ]
    parts = [
        ("三项联合信条", "宣告 · 教导 · 守护", C["蓝"], [1, 2, 3]),
        ("大公与末世", "三大信经与再来的安慰", C["金"], [4, 5, 6]),
    ]
    story = [
        ("受逼迫而告白", "比利时信条向君王表明信仰", C["绿"], [1]),
        ("教导下一代", "海德堡一年 52 主日", C["蓝"], [2]),
        ("守住恩典", "多特回应抗辩书", C["红"], [3]),
        ("盼望那日", "再来是安慰，不是密码", C["金"], [5, 6, 4]),
    ]
    return render("tfu", "图标记忆地图 · 三项联合信条",
                  [("3", "份信条"), ("1561–19", "年间"), ("1", "信仰"), ("末世", "安慰")],
                  [("比利时", C["绿"]), ("海德堡", C["蓝"]), ("多特", C["红"])],
                  tiles, parts, story)

def map_videos():
    tiles = [
        _t(1, "🔁", "渐进平行", "自制动画：七段重播到终局", C["金"], "#v0", "启1:19"),
        _t(2, "🏙️", "两座城", "自制动画：巴比伦与新耶路撒冷", C["青"], "#v0", "启21:2"),
        _t(3, "▶️", "工程上集", "圣经工程：启示录上集（1–11）", C["蓝"], "#v1", "启5:6"),
        _t(4, "▶️", "工程下集", "圣经工程：启示录下集（12–22）", C["紫"], "#v1", "启12:1"),
        _t(5, "🎙️", "史普罗概览", "Ligonier：启示录概览", C["橙"], "#v2", "启1:1"),
        _t(6, "📅", "写作年代", "Ligonier：写作年代讲座", C["红"], "#v2", "启1:9"),
        _t(7, "⏳", "千禧年", "Ligonier：千禧年讲座", C["绿"], "#v2", "启20:4"),
        _t(8, "✅", "查证说明", "官方嵌入核实与未收录", C["金"], "#v3", "启22:18"),
    ]
    parts = [
        ("自制离线", "不依赖网络的示意图动画", C["金"], [1, 2]),
        ("圣经工程", "官方简体概览", C["蓝"], [3, 4]),
        ("Ligonier", "英语讲解（有对照说明）", C["橙"], [5, 6, 7]),
        ("核验", "只嵌入已核实的官方源", C["金"], [8]),
    ]
    story = [
        ("先看结构", "渐进平行与两座城", C["金"], [1, 2]),
        ("再看概览", "1–11 与 12–22", C["蓝"], [3, 4]),
        ("对照认信", "讲座要与信条并读", C["绿"], [5, 6, 7, 8]),
    ]
    return render("vid", "图标记忆地图 · 视频与动画",
                  [("2", "自制"), ("2", "工程"), ("3", "Ligonier"), ("官方", "可嵌")],
                  [("自制离线", C["金"]), ("圣经工程", C["蓝"]), ("Ligonier", C["橙"])],
                  tiles, parts, story)

def map_sources():
    tiles = [
        _t(1, "📘", "CCI 原文", "三项联合信条与三大信经逐字", C["蓝"], "#s1", "cci"),
        _t(2, "📖", "和合本修订版", "RCUV 2010 离线经文弹出", C["金"], "#s2", "启21:3"),
        _t(3, "🗺️", "地图底图", "Natural Earth 与多源实时地图", C["青"], "#s1-2", ""),
        _t(4, "🎬", "官方视频", "oEmbed 核实后才嵌入", C["橙"], "videos.html", ""),
        _t(5, "✅", "自动校验", "构建时核对 CCI 现场原文", C["绿"], "#s2", ""),
        _t(6, "🏷️", "v1", "2026-10-31 首次发布", C["紫"], "#s4", ""),
        _t(7, "🏷️", "v4", "三级目录与滚动优化", C["紫"], "#s4", ""),
        _t(8, "🏷️", "v5", "经文弹出与资料页底", C["紫"], "#s4", ""),
        _t(9, "🏷️", "v7", "全章经文、全文背诵与全站搜索", C["金"], "#s4", ""),
    ]
    # avoid wrapping 'cci' as a ref - don't put invalid refs. Use empty or real.
    tiles[0]["ref"] = "启22:18"
    parts = [
        ("权威来源", "圣经、信条、译本", C["蓝"], [1, 2]),
        ("可视化来源", "地图与视频", C["青"], [3, 4]),
        ("版本记录", "可持续回溯", C["紫"], [5, 6, 7, 8, 9]),
    ]
    story = [
        ("原文先行", "信经信条一字不改", C["蓝"], [1, 5]),
        ("经文可查", "修订版离线打包", C["金"], [2]),
        ("持续发布", "版本可回退", C["紫"], [6, 7, 8, 9, 3, 4]),
    ]
    return render("src", "图标记忆地图 · 来源与版本",
                  [("3", "大信经"), ("3", "项信条"), ("1", "译本"), ("v7", "本版")],
                  [("权威来源", C["蓝"]), ("可视化来源", C["青"]), ("版本记录", C["紫"])],
                  tiles, parts, story)

def map_symbols():
    rows = [
        (1, "7️⃣", "七", "完全：神的工作", "#t6", "启1:4"),
        (2, "📏", "十二", "神的子民：支派与使徒", "#t6", "启21:12"),
        (3, "⏳", "三载半", "被缩短的逼迫时期", "#t6", "启11:2"),
        (4, "6️⃣", "六百六十六", "仿冒的完全：人的数目", "#t6", "启13:18"),
        (5, "🔟", "十", "全部、完满的量", "#t6", "启2:10"),
        (6, "🐑", "羔羊", "被杀却站立", "#t6", "启5:6"),
        (7, "🐉", "龙", "古蛇、魔鬼、撒但", "#t6", "启12:9"),
        (8, "🕯️", "灯台", "教会", "#t6", "启1:20"),
        (9, "🏙️", "两座城", "巴比伦与新耶路撒冷", "#t6", "启21:2"),
        (10, "📜", "书卷", "历史在羔羊手中", "#t6", "启5:1"),
    ]
    tiles = [_t(n, e, s, f, C["金"] if n <= 5 else C["紫"], h, r) for n, e, s, f, h, r in rows]
    parts = [
        ("数字", "象征，不是密码", C["金"], [1, 2, 3, 4, 5]),
        ("图像", "旧约里已有的记号", C["紫"], [6, 7, 8, 9, 10]),
    ]
    story = [
        ("神的完全", "七与十二", C["金"], [1, 2, 5]),
        ("受苦有限期", "三载半", C["橙"], [3]),
        ("仿冒被揭穿", "666 与龙", C["红"], [4, 7]),
        ("羔羊与两座城", "历史的主人与终局", C["绿"], [6, 8, 9, 10]),
    ]
    return render("symb", "图标记忆地图 · 数字与象征",
                  [("5", "关键数字"), ("5", "核心图像"), ("1", "原则"), ("以经", "解经")],
                  [("数字", C["金"]), ("图像", C["紫"])],
                  tiles, parts, story)

# page hooks
def for_index():
    return map_index()

def for_guide():
    return map_pages()

def for_bible():
    return map_bible_covenant()

def for_bible_titles():
    return map_titles()

def for_history():
    return map_history()

def for_structure():
    return map_cycles()

def for_structure_sevens():
    return _sevens("structure")

def for_structure_views():
    return map_views()

def for_structure_beats():
    return map_beats()

def for_structure_symb():
    return map_symbols()

def for_churches():
    return map_churches()

def for_seals():
    return _sevens("seals")

def for_conflict():
    return map_conflict()

def for_victory():
    return map_victory()

def for_doctrine():
    return map_doctrine()

def for_creeds():
    return map_creeds()

def for_forms():
    return map_forms_overview() + map_hc() + map_bc() + map_dort()

def for_videos():
    return map_videos()

def for_memory():
    return map_index()  # 22 chapters, same tiles, already link to chapter pages

def for_sources():
    return map_sources()
