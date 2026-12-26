# -*- coding: utf-8 -*-
import json, re, html as H
from bible import verses
CCI = "/workspace/cci"
VER = "v8.0.0"; DATE = "2026-12-26"; ASSET_V = "20261226v8"
def strip(t): return re.sub(r'\^\d+', '', t)
_c = json.load(open(f"{CCI}/creeds.json")); _h = json.load(open(f"{CCI}/heidelberg.json"))
_b = json.load(open(f"{CCI}/belgic.json")); _d = json.load(open(f"{CCI}/dort.json"))
HCQ = {q['q']: dict(q, ld=l['number'], url=l.get('url', _h['url'])) for l in _h['lordsdays'] for q in l['questions']}
BCA = {a['number']: a for a in _b['articles']}
DH = {1: _d['heads'][0], 2: _d['heads'][1], 3: _d['heads'][2], 4: _d['heads'][2], 5: _d['heads'][3]}
DLAB = {1: "第一项教义", 2: "第二项教义", 3: "第三、四项教义", 4: "第三、四项教义", 5: "第五项教义"}
CREEDS = _c
QUOTES = []   # (source_key, text) for verification
def bc_body(n): return strip(BCA[n]['text']).split('\n\n- ')[0].strip()
def dort_art(h, n):
    for a in DH[h]['articles']:
        if a['number'] == n: return a
    raise KeyError((h, n))
def dort_body(h, n): return strip(dort_art(h, n)['text']).split('\n\n- ')[0].strip()
def esc(s): return H.escape(s, quote=True)

def cq(item, compact=False):
    """返回逐字引文块（来自 ccifellowship.org）。item: ('hc',n[,excerpt]) / ('bc',n[,excerpt]) / ('dort',head,n[,excerpt])"""
    kind = item[0]
    if kind == 'hc':
        n = item[1]; q = HCQ[n]; full = strip(q['answer']); qq = strip(q['question'])
        ex = item[2] if len(item) > 2 else None
        label = f"海德堡要理问答 第{n}问（主日{q['ld']}）"; url = q['url']
        body = ex or full
        if ex: assert ex in full, ("HC", n, ex)
        QUOTES.append(('hc', n, body)); QUOTES.append(('hcq', n, qq))
        inner = f'<p class="q">{esc(qq)}</p><p class="a">{esc(body)}</p>'
        cls = "hc"
    elif kind == 'bc':
        n = item[1]; a = BCA[n]; full = bc_body(n); ex = item[2] if len(item) > 2 else None
        if ex: assert ex in full, ("BC", n, ex)
        body = ex or full; label = f"比利时信条 {a['title']}"; url = a['url']
        QUOTES.append(('bc', n, body)); inner = "".join(f'<p>{esc(p)}</p>' for p in body.split('\n\n') if p.strip()); cls = "bc"
    else:
        h, n = item[1], item[2]; a = dort_art(h, n); full = dort_body(h, n); ex = item[3] if len(item) > 3 else None
        if ex: assert ex in full, ("DORT", h, n, ex)
        body = ex or full; label = f"多特信经 {DLAB[h]} {a['title']}"; url = a['url']
        QUOTES.append(('dort', (h, n), body)); inner = "".join(f'<p>{esc(p)}</p>' for p in body.split('\n\n') if p.strip()); cls = "dt"
    part = "（节录）" if len(item) > (3 if kind == 'dort' else 2) else ""
    return (f'<blockquote class="cci {cls}" data-cci="{kind}"><div class="cci-h"><span class="tag">{"📘" if cls=="hc" else "📗" if cls=="bc" else "📕"} {esc(label)}{part}</span>'
            f'<a href="{url}" target="_blank" rel="noopener">CCI 原文 ↗</a></div>{inner}</blockquote>')

VCACHE = {}
def vtext(ref):
    if ref in VCACHE: return VCACHE[ref]
    t = None
    try:
        import rcuv
        t = rcuv.verses(ref)
    except Exception as e:
        print("RCUV FAIL", ref, e); t = None
    VCACHE[ref] = t; return t

def md(s):
    s = esc(s).replace("&quot;", "\"")
    def vref(m):
        # 只输出出处文字，由 vref.wrap 统一套上可点击标记（弹出 RCUV，不把经文写进 HTML）
        return esc(H.unescape(m.group(1)))
    s = re.sub(r'\{\{(.+?)\}\}', vref, s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b class="key">\1</b>', s)
    s = re.sub(r'!!(.+?)!!', r'<span class="hard">\1</span>', s)
    s = re.sub(r'==(.+?)==', r'<span class="cov">\1</span>', s)
    s = re.sub(r'\[\[(.+?)\]\]', r'<span class="term">\1</span>', s)
    s = re.sub(r'~~(.+?)~~', r'<span class="mem">\1</span>', s)
    s = re.sub(r'\+\+(.+?)\+\+', r'<span class="app">\1</span>', s)
    return s

def call(kind, title, text):
    ic={"key":"💎","hard":"⚠️","mem":"🧠","conf":"📘","app":"🌱"}
    return f'<div class="callout {kind}-c"><b>{ic.get(kind,"💡")} {title}</b><p>{md(text)}</p></div>'

def verse_card(ref, cls=""):
    import rcuv
    t = rcuv.verses(ref)
    assert t, ref
    return f'<figure class="kv {cls}"><blockquote>{esc(t)}</blockquote><figcaption>— {esc(ref)}（和合本修订版）</figcaption></figure>'

NAV_GROUPS = [
    ("①", "📖", "启示录", [
        ("1.1", "index.html", "📖", "启示录", "圣经与圣约全景·首尾呼应·救赎史终幕"),
    ]),
    ("②", "🧭", "背景与结构", [
        ("2.1", "history.html", "🗺️", "背景·时间·地图", "多米田·帝王崇拜·拔摩岛与七城"),
        ("2.2", "structure.html", "🧩", "结构·解经方法", "七段渐进平行·印号碗·四派·千禧年"),
    ]),
    ("③", "📜", "逐章深读", [
        ("3.1", "churches.html", "🕯️", "七教会（1–3）", "人子在灯台中间·七城背景·逐章全文"),
        ("3.2", "seals.html", "📯", "印与号（4–11）", "宝座羔羊·七印七号·两个见证人"),
        ("3.3", "conflict.html", "🐉", "大争战（12–16）", "妇人与龙·两兽·锡安山·七碗"),
        ("3.4", "victory.html", "👑", "得胜与新天地（17–22）", "巴比伦·婚筵·千禧年·新耶路撒冷"),
    ]),
    ("④", "🔍", "专题与教义", [
        ("4.1", "topics.html", "🔥", "核心专题", "天上敬拜·殉道见证·旧约互文·终末伦理"),
        ("4.2", "doctrine.html", "⚖️", "教义·信条对照", "十大教义·三项联合信条与威斯敏斯特"),
    ]),
    ("⑤", "🕊️", "信经与背诵", [
        ("5.1", "creeds.html", "🕊️", "三大普世信经", "使徒·尼西亚·亚他那修背诵与对比"),
        ("5.2", "forms.html", "📘", "三项联合信条", "比利时37条·海德堡129问·多特全文"),
        ("5.3", "memory.html", "🧠", "记忆·术语·自测", "口诀·22章钥字·术语表·小考·22天计划"),
    ]),
    ("⑥", "🗂️", "影音与导览", [
        ("6.1", "videos.html", "🎬", "视频与动画", "官方概览·渐进平行与两座城动画"),
        ("6.2", "guide.html", "🧭", "学习导览与地图", "学习路线·思维导图·22章一览·标注体系"),
        ("6.3", "sources.html", "📚", "来源与校验", "逐字来源·CCI校验·版本记录"),
    ]),
]

NAV = [(fn, ic, t) for _, _, _, items in NAV_GROUPS for _, fn, ic, t, _ in items]
PAGE_NUM = {fn: num for _, _, _, items in NAV_GROUPS for num, fn, _, _, _ in items}
PAGE_SUB = {fn: sub for _, _, _, items in NAV_GROUPS for _, fn, _, _, sub in items}

_CN = "零一二三四五六七八九十"
def cn_num(n):
    if n <= 10: return "十" if n == 10 else _CN[n]
    if n < 20: return "十" + _CN[n - 10]
    a, b = divmod(n, 10)
    return _CN[a] + "十" + (_CN[b] if b else "")

def _plain_head(inner):
    txt = re.sub(r'<[^>]+>', '', inner)
    txt = H.unescape(txt)
    txt = re.sub(r'^[一二三四五六七八九十]+、\s*', '', txt)
    txt = re.sub(r'^\d+(?:\.\d+)*\s+', '', txt)
    return re.sub(r'\s+', ' ', txt).strip()

def _strip_lead_num(inner):
    inner = re.sub(r'^(\s*)<span class="hn">[^<]*</span>\s*', r'\1', inner)
    m = re.match(r'^((?:<[^>]+>\s*)*)(.*)$', inner, re.S)
    prefix, rest = (m.group(1), m.group(2)) if m else ('', inner)
    rest = re.sub(
        r'^((?:[^\w\u4e00-\u9fff]|&[^;]+;)*)(?:[一二三四五六七八九十]+、|\d+(?:\.\d+)*\s+)',
        r'\1', rest, count=1)
    return prefix + rest

_HEAD_RE = re.compile(r'<h([234])(\s[^>]*)?>(.*?)</h\1>', re.S)

def number_headings(body, pageno):
    sec = 0; sub = 0; sub3 = 0; auto = 0; heads = []
    def repl(m):
        nonlocal sec, sub, sub3, auto
        lv = int(m.group(1)); attrs = m.group(2) or ''; inner = m.group(3)
        # Only include h4 in TOC/numbering if it has an explicit id or data-toc
        if lv == 4 and ('id="' not in attrs and 'data-toc=' not in attrs):
            return m.group(0)
        mid = re.search(r'\bid="([^"]+)"', attrs)
        if not mid:
            auto += 1; hid = f'p{pageno}s{auto}'
            attrs = (attrs or '') + f' id="{hid}"'
        else:
            hid = mid.group(1)
        if lv == 2:
            sec += 1; sub = 0; sub3 = 0; num = f'{cn_num(sec)}、'
        elif lv == 3:
            if sec == 0: sec = 1
            sub += 1; sub3 = 0; num = f'{sec}.{sub}'
        else:
            if sec == 0: sec = 1
            if sub == 0: sub = 1
            sub3 += 1; num = f'{sec}.{sub}.{sub3}'
        text = _plain_head(inner)
        heads.append((lv, hid, num, text))
        inner2 = _strip_lead_num(inner)
        return f'<h{lv}{attrs}><span class="hn">{num}</span> {inner2}</h{lv}>'
    return _HEAD_RE.sub(repl, body), heads

def _toc_short(text, lv):
    t = re.sub(r'^启示录\s*(?=第\d+章)', '', text)
    if lv >= 3 and len(t) > 26:
        t = re.sub(r'（[^）]{4,}）$', '', t).strip()
    return t

def build_page_toc(heads):
    """Reference-style 3-level collapsible page TOC (一、 / 1.1 / 1.1.1)."""
    items = []; cur1 = None; cur2 = None
    for lv, hid, num, text in heads:
        if lv == 2:
            cur1 = {'hid': hid, 'num': num, 'text': text, 'kids': []}
            items.append(cur1); cur2 = None
        elif lv == 3:
            if cur1 is None:
                cur1 = {'hid': hid, 'num': '一、', 'text': '导言', 'kids': []}
                items.append(cur1)
            cur2 = {'hid': hid, 'num': num, 'text': text, 'kids': []}
            cur1['kids'].append(cur2)
        else:
            if cur2 is None:
                if cur1 is None:
                    cur1 = {'hid': hid, 'num': '一、', 'text': '导言', 'kids': []}
                    items.append(cur1)
                cur2 = {'hid': hid, 'num': '1.1', 'text': '小节', 'kids': []}
                cur1['kids'].append(cur2)
            cur2['kids'].append((hid, num, text))
    out = ['<nav class="toc-tree" id="toctree" aria-label="本页目录"><ul class="tree">']
    for i1, it1 in enumerate(items, 1):
        k1 = f's{i1}'
        has1 = bool(it1['kids'])
        tw1 = '<button type="button" class="tg" aria-expanded="true" aria-label="展开/收起">▾</button>' if has1 else '<button type="button" class="tg leaf" tabindex="-1" aria-hidden="true">▾</button>'
        out.append(f'<li class="l1 toc-n t1" data-k="{k1}"><div class="row">{tw1}<a href="#{it1["hid"]}"><span class="n">{esc(it1["num"])}</span>{esc(_toc_short(it1["text"], 1))}</a></div>')
        if has1:
            out.append('<ul>')
            for i2, it2 in enumerate(it1['kids'], 1):
                k2 = f'{k1}-{i2}'
                has2 = bool(it2['kids'])
                tw2 = '<button type="button" class="tg" aria-expanded="true" aria-label="展开/收起">▾</button>' if has2 else '<button type="button" class="tg leaf" tabindex="-1" aria-hidden="true">▾</button>'
                out.append(f'<li class="l2 toc-n t2" data-k="{k2}"><div class="row">{tw2}<a href="#{it2["hid"]}"><span class="n">{esc(it2["num"])}</span> {esc(_toc_short(it2["text"], 2))}</a></div>')
                if has2:
                    out.append('<ul>')
                    for i3, (hid3, num3, txt3) in enumerate(it2['kids'], 1):
                        out.append(f'<li class="l3 toc-n t3" data-k="{k2}-{i3}"><div class="row"><button type="button" class="tg leaf" tabindex="-1" aria-hidden="true">▾</button><a href="#{hid3}"><span class="n">{esc(num3)}</span> {esc(_toc_short(txt3, 3))}</a></div></li>')
                    out.append('</ul>')
                out.append('</li>')
            out.append('</ul>')
        out.append('</li>')
    out.append('</ul></nav>')
    return ''.join(out)

def build_site_nav_pane(current_fn):
    """Synced whole-site navigation pane inside TOC (①–⑥, 1.1–6.3)."""
    out = ['<nav class="toc-site" id="tocsite" hidden aria-label="全站导航">']
    for gn, gi, gtitle, items in NAV_GROUPS:
        g_on = any(fn == current_fn for _, fn, _, _, _ in items)
        out.append(f'<div class="tsg{" on" if g_on else ""}"><div class="tsgh"><span class="gn">{gn}</span>{gi} {esc(gtitle)}</div><div class="tsgl">')
        for num, fn, ic, title, sub in items:
            on = ' class="on" aria-current="page"' if fn == current_fn else ''
            out.append(f'<a href="{fn}"{on}><span class="pn">{num}</span><span class="ti">{ic} {esc(title)}</span><small>{esc(sub)}</small></a>')
        out.append('</div></div>')
    out.append('</nav>')
    return ''.join(out)

_PAGES = []
_BOOT = ("<script>try{var t=localStorage.getItem('rv-theme');if(t)document.documentElement.dataset.theme=t;"
         "if(localStorage.getItem('rv-toc')==='0')document.documentElement.classList.add('toc-off');"
         "var w=+localStorage.getItem('rv-tocw');if(w>=220&&w<=560)document.documentElement.style.setProperty('--tocw',w+'px')}"
         "catch(e){}</script>")
_SPEC = ('<script type="speculationrules">{"prefetch":[{"source":"document","where":{"and":[{"href_matches":"/*.html"}]},'
         '"eagerness":"eager"}],"prerender":[{"source":"document","where":{"and":[{"href_matches":"/*.html"}]},'
         '"eagerness":"moderate"}]}</script>')

def page(fn, title, sub, body, hero_cls="", extra_head=""):
    _PAGES.append((fn, title, sub, body, hero_cls, extra_head))
    return "\0PENDING\0"


PAGE_SRC = {
  "index.html": ["「宗主条约」格式与七封书信的对应，参改革宗学者 Meredith Kline 等对圣约结构的研究；本站只取这一观察，不作其全部体系的背书。"],
  "history.html": ["年表年代多为学界常用近似值；写作年代本站采晚期说（约主后 95 年），并并列早期说。地图路线为示意，不代表可复原的精确古道。"],
  "structure.html": ["四种解经学派与千禧年观点力求公平陈述；本站立场为欧陆改革宗常见的渐进平行与无千禧年。"],
  "churches.html": ["七城考古与文化特征据公开遗址说明与书信本文整理，路线为示意。"],
  "topics.html": ["四大专题依据欧陆改革宗认信立场整理，所有信条与要理引文均逐字核自 ccifellowship.org 或 RTF-USA 译本；经文出处均可点击弹出和合本修订版。"],
  "videos.html": ["嵌入视频均来自已核实的官方频道（YouTube oEmbed + 页面 playableInEmbed: true，2026-11-14 核对）。封面为官方缩略图并本地保存；仅在点击后加载 youtube-nocookie，不自动播放。圣经工程不是认信改革宗；史普罗部分讲座偏向早期写作说 / 部分过去派，各则有对照说明。未能核实圣经工程官方哔哩哔哩镜像，故不嵌入第三方搬运；可在 bibleproject.com/zh-hans 观看官方中文。"],
  "creeds.html": ["三大信经背诵版正文逐字取自 ccifellowship.org《敬拜手册·普世信经》。只按句号/分号分行以便背诵，不改标点与字词；亚他那修信经保留原文编号。"],
  "forms.html": ["三项联合信条导言、节录与全文逐字取自 ccifellowship.org（比利时信条 37 条、海德堡要理问答 52 主日 129 问、多特信经五项教义）；多特信经第四、五点在 CCI 网站原文合并为第三、四项教义。"],
  "doctrine.html": ["威斯敏斯特引文取自 RTF-USA 简体中文译本（贾少彬 译），用于补充说明，与欧陆三项联合信条分列标注。"],
  "guide.html": ["本页汇集学习路线、全书思维导图、22 章速查一览与全站标注颜色说明，便于宏观复习与快速跳转。"],
  "sources.html": ["逐字校验由 build/verify.py 自动对照 ccifellowship.org 现场网页与本地缓存执行；未匹配的引号短语在校验页公开说明。"],
}
COMMON_SRC = [
  "神学立场：欧陆改革宗（三项联合信条 + 三大普世信经）。",
  "信经与三项联合信条所有引文均逐字取自 ccifellowship.org；经文弹窗采用中文和合本修订版（RCUV 2010）。",
  "本页所有引用与转换说明统一置于页底，不打断正文阅读；各模块标注色块在明暗双主题下均经高对比度校验。",
]

LEGEND_HTML = (
    '<div class="legend-in">'
    '<span class="key">金字＝核心重点</span>'
    '<span class="hard">红波浪＝解经难点</span>'
    '<span class="cov">紫下划线＝圣约脉络</span>'
    '<span class="term">青虚线＝神学术语</span>'
    '<span class="mem">琥珀波浪＝必背口诀</span>'
    '<span class="app">绿下划线＝今日应用</span>'
    '<span class="lg-vr">📖 点按蓝色出处，弹出和合本修订版</span>'
    '<span class="lg-cci">📘📗📕📒 CCI 逐字引文 · 📙 威斯敏斯特</span>'
    '</div>'
)

def srcfoot(fn):
    items = COMMON_SRC + PAGE_SRC.get(fn, [])
    lis = "".join(f"<li>{x}</li>" for x in items)
    return (f'<section class="srcfoot" id="srcfoot">'
            f'<details class="src-leg"><summary>🎨 颜色与标记说明</summary>{LEGEND_HTML}</details>'
            f'<details><summary>📚 本页资料与说明</summary><ul>{lis}</ul></details></section>')

def write_all(D):
    import vref
    vref.REFS.clear(); vref.STATS['refs']=0; vref.STATS['pages'].clear()
    nav_title = {h: t for h, _, t in NAV}
    built = []
    for i, (fn, title, sub, body, hero_cls, extra_head) in enumerate(_PAGES, 1):
        body2, heads = number_headings(body, i)
        built.append((i, fn, title, sub, body2, hero_cls, extra_head, heads))
    for i, fn, title, sub, body, hero_cls, extra_head, heads in built:
        toc_page = build_page_toc(heads)
        toc_site = build_site_nav_pane(fn)
        html = render_page(fn, title, sub, body, hero_cls, extra_head, toc_page, toc_site, i)
        n0 = vref.STATS['refs']
        html = vref.wrap(html)
        vref.STATS['pages'][fn] = vref.STATS['refs'] - n0
        open(f"{D}/{fn}", "w", encoding="utf-8").write(html)
        print("wrote", fn, len(html)//1024, "KB", len(heads), "heads", "refs", vref.STATS['pages'][fn])
    import rcuv, os
    sidx = []
    for i, fn, title, sub, body, hero_cls, extra_head, heads in built:
        plain_body = re.sub(r'(?s)<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<div class="ch-verses">.*?</div>|<div class="rbody">.*?</div>', ' ', body)
        parts = re.split(r'(<h[23][^>]*id="[^"]+"[^>]*>.*?</h[23]>)', plain_body, flags=re.S)
        intro_txt = re.sub(r'<[^>]+>', ' ', parts[0])
        intro_txt = re.sub(r'\s+', ' ', H.unescape(intro_txt)).strip()[:220]
        sidx.append({"p": fn, "t": nav_title.get(fn, title), "h": title, "id": "", "s": (sub + " " + intro_txt)[:240]})
        for k in range(1, len(parts), 2):
            hm = re.search(r'id="([^"]+)"', parts[k])
            hid = hm.group(1) if hm else ""
            htxt = _plain_head(re.sub(r'^<h[23][^>]*>|</h[23]>$', '', parts[k]))
            seg = re.sub(r'<[^>]+>', ' ', parts[k+1] if k+1 < len(parts) else '')
            seg = re.sub(r'\s+', ' ', H.unescape(seg)).strip()[:260]
            if htxt:
                sidx.append({"p": fn, "t": nav_title.get(fn, title), "h": htxt, "id": hid, "s": seg})
    os.makedirs(os.path.join(D, "assets", "data"), exist_ok=True)
    open(os.path.join(D, "assets", "data", "search.json"), "w", encoding="utf-8").write(
        json.dumps(sidx, ensure_ascii=False, separators=(",", ":"))
    )
    print(f"wrote search.json: {len(sidx)} entries")
    rcuv.build_json(D, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vstats.json"))
    _PAGES.clear()

def render_page(fn, title, sub, body, hero_cls, extra_head, toc_page, toc_site, pageno):
    # Reference-style grouped top-bar nav (①–⑥)
    nav_groups_html = []
    drop_groups_html = []
    for gn, gi, gtitle, items in NAV_GROUPS:
        g_on = any(h == fn for _, h, _, _, _ in items)
        links = "".join(
            f'<a href="{h}" class="{"on" if h==fn else ""}"><span class="pn">{num}</span>{ic} {esc(t)}<small>{esc(sb)}</small></a>'
            for num, h, ic, t, sb in items
        )
        nav_groups_html.append(
            f'<div class="ng{" on" if g_on else ""}">'
            f'<button type="button" class="ngb" aria-haspopup="true" aria-expanded="false">'
            f'<span class="gn">{gn}</span><span class="gi">{gi}</span>{esc(gtitle)}<i>▾</i></button>'
            f'<div class="ndd" role="menu"><b class="ndh">{gn} {esc(gtitle)}</b>{links}</div></div>'
        )
        drop_groups_html.append(f'<div class="ndg"><b class="ndh">{gn} {gi} {esc(gtitle)}</b>{links}</div>')
    nav = "".join(nav_groups_html)
    nav_drop = "".join(drop_groups_html)

    idx = [h for h, _, _ in NAV].index(fn)
    prv = NAV[idx-1] if idx > 0 else None; nxt = NAV[idx+1] if idx < len(NAV)-1 else None
    pn = '<nav class="pn">' + (f'<a href="{prv[0]}">← {PAGE_NUM[prv[0]]} {prv[1]} {prv[2]}</a>' if prv else '<span></span>') + (f'<a href="{nxt[0]}">{PAGE_NUM[nxt[0]]} {nxt[1]} {nxt[2]} →</a>' if nxt else '<span></span>') + '</nav>'
    maps = 'class="livemap' in body
    head = extra_head + (f'<link rel="stylesheet" href="assets/vendor/leaflet/leaflet.css?v={ASSET_V}">' if maps else '')
    foot = f'<script src="assets/app.js?v={ASSET_V}" defer></script><script src="assets/verse.js?v={ASSET_V}" defer></script><script src="assets/mmap.js?v={ASSET_V}" defer></script>' + (f'<script src="assets/maps.js?v={ASSET_V}" defer></script>' if maps else '')
    prefetch = ""
    if prv: prefetch += f'<link rel="prefetch" href="{prv[0]}">'
    if nxt: prefetch += f'<link rel="prefetch" href="{nxt[0]}">'
    pnum = PAGE_NUM.get(fn, str(pageno))
    h1 = esc(title)
    sub_e = esc(sub)
    return (
        '<!doctype html><html lang="zh-CN" data-theme="night"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 100 100%27%3E%3Ctext y=%27.9em%27 font-size=%2790%27%3E%F0%9F%93%96%3C/text%3E%3C/svg%3E">'
        f'<title>{h1} · 启示录 欧陆改革宗研读</title><meta name="description" content="{sub_e}">'
        f'{_BOOT}{_SPEC}{prefetch}'
        f'<link rel="stylesheet" href="assets/style.css?v={ASSET_V}">{head}</head><body>'
        '<div class="bg" aria-hidden="true"><i></i><i></i><i></i></div><div id="prog"></div>'
        '<header class="top" id="topbar"><button id="tocbtn" class="ib" aria-label="目录" title="显示/隐藏目录 (T)">☰</button>'
        '<a class="brand" href="index.html">📖 <b>启示录</b><span class="t"> · 欧陆改革宗</span><small>v8</small></a>'
        f'<nav class="mainnav" aria-label="主导航">{nav}</nav>'
        '<button id="searchbtn" class="ib" aria-label="全站搜索" title="全站搜索 (/)">🔍</button>'
        '<button id="navbtn" class="ib" aria-label="全站分组导航" title="全站分组导航">▦</button>'
        '<button id="themebtn" class="ib" aria-label="切换明暗主题" title="切换明暗主题">🌗</button></header>'
        f'<div class="navdrop" id="navdrop" aria-label="全站分组导航">{nav_drop}</div>'
        '<div id="searchbox" class="sbox" hidden role="dialog" aria-modal="true" aria-label="全站搜索">'
        '<div class="sbox-in glass"><div class="sbox-h"><input id="sq" type="search" placeholder="搜索全站 15 页内容（如：敬拜、殉道、无千禧年、老底嘉、海德堡）…" autocomplete="off">'
        '<button type="button" class="ib sm" id="sx" aria-label="关闭搜索">✕</button></div>'
        '<div class="sbox-meta" id="smeta">输入关键词即时检索全站标题与正文</div>'
        '<div class="sbox-res" id="sres"></div></div></div>'
        '<aside id="toc" class="toc" aria-label="目录导航">'
        '<div class="toc-h"><b>📑 目录导航</b><button type="button" class="ib sm" id="tocx" aria-label="收起目录" title="收起目录">✕</button></div>'
        '<div class="toc-tabs" role="tablist" aria-label="目录视图">'
        '<button type="button" class="toctab on" data-view="page" role="tab" aria-selected="true">📑 本页目录</button>'
        '<button type="button" class="toctab" data-view="site" role="tab" aria-selected="false">🗂️ 全站导航</button></div>'
        '<div id="tocPagePane">'
        '<div class="toclv" role="group" aria-label="目录展开层级"><span>展开到</span>'
        '<button type="button" data-lv="1" aria-pressed="false">1级</button>'
        '<button type="button" data-lv="2" aria-pressed="false">2级</button>'
        '<button type="button" data-lv="3" aria-pressed="false">3级</button>'
        '<button type="button" data-lv="9" id="tocAll" aria-pressed="true" class="on">全部</button></div>'
        '<div class="toc-qwrap"><input id="tocq" type="search" placeholder="🔍 筛选本页目录…" aria-label="筛选目录"></div>'
        f'{toc_page}</div>'
        f'{toc_site}'
        '<div id="tocgrip" class="toc-grip" role="separator" aria-orientation="vertical" aria-label="拖动调整目录宽度" tabindex="0"></div></aside>'
        '<div id="scrim"></div>'
        f'<main id="main"><section class="hero {hero_cls}"><div class="hero-in">'
        f'<p class="eyebrow">启示录 · 欧陆改革宗研读 · {VER}</p>'
        f'<h1><span class="hn">{pnum}</span> {title}</h1><p class="sub">{sub}</p></div></section>'
        f'{body}{pn}'
        f'{srcfoot(fn)}'
        f'<footer class="foot glass"><p>启示录 · Revelation-{DATE.replace("-","")}-{VER}-GROKstudy · <a href="#srcfoot">本页资料与说明</a></p></footer>'
        '</main><button id="totop" class="fab" aria-label="回到顶部">↑</button>'
        f'{foot}</body></html>'
    )

_W = json.load(open("/workspace/Westminster-Standards-GROKstudy/generator/data/standards.json"))
def _ws(t): return re.sub(r'⟦\d+⟧', '', t)
def wq(kind, a, b=None, ex=None):
    """威斯敏斯特引文（RTF-USA 简体中文译本，贾少彬 译）。kind: wcf(ch,sec) / wsc(q) / wlc(q)"""
    if kind == 'wcf':
        full = _ws(_W['wcf'][a-1]['secs'][b-1]['text']); label = f"威斯敏斯特信仰告白 {a}.{b}（{_W['wcf'][a-1]['title']}）"
    else:
        it = _W[kind][a-1]; full = _ws(it['ques']) + "　" + _ws(it['ans']); label = ("威斯敏斯特小要理问答" if kind=='wsc' else "威斯敏斯特大要理问答") + f" 第{a}问"
    body = ex or full
    if ex: assert ex in full, (kind, a, b, ex)
    QUOTES.append(('w'+kind, (a, b), body))
    return (f'<blockquote class="cci ws" data-cci="w"><div class="cci-h"><span class="tag">📙 {esc(label)}{"（节录）" if ex else ""}</span>'
            f'<span class="src">RTF-USA 中文译本</span></div><p>{esc(body)}</p></blockquote>')

_CORP = json.load(open("/workspace/cci_crawl/corpus.json"))
def cx(path, text, label):
    """CCI 网站其他内容（讲道/书籍/疑难解答）逐字节录。path 形如 /books/i-belong/19"""
    full = _CORP[path]["text"]; assert text in full, (path, text[:30])
    url = "https://ccifellowship.org" + path
    QUOTES.append(('cx', path, text))
    inner = "".join(f'<p>{esc(p)}</p>' for p in text.split('\n') if p.strip())
    return (f'<blockquote class="cci cx" data-cci="cx"><div class="cci-h"><span class="tag">📒 {esc(label)}（节录）</span>'
            f'<a href="{url}" target="_blank" rel="noopener">CCI 原文 ↗</a></div>{inner}</blockquote>')
