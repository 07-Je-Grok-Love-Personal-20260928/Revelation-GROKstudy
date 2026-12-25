# -*- coding: utf-8 -*-
import math
from common import md, esc, cq, verse_card, vtext
from churches import VIEWS
from sec_a import S1,S2,S3,C1,C2,C3
from sec_b import S4,S5,S6,S7,C4,C5,C6,C7
from chap_extra import PAR_COMM, COV_THEO
import rcuv

SECS=[(S1,C1),(S2,C2),(S3,C3),(S4,C4),(S5,C5),(S6,C6),(S7,C7)]
ALLC=[c for _,cs in SECS for c in cs]
SEC_OF={c["c"]:s for s,cs in SECS for c in cs}

def sbar(ol):
    seg="".join(f'<div class="seg" style="flex:1" title="{esc(r)} {esc(t)}"><b>{esc(r)}</b><span>{esc(t)}</span></div>' for r,t in ol)
    return f'<div class="sbar">{seg}</div>'

def views(sid):
    p,h,f,i,r=VIEWS[sid]
    rows=[("⏮️","过去派 Preterist",p,"pv"),("📜","历史派 Historicist",h,"hv"),("⏭️","未来派 Futurist",f,"fv"),("💡","理想派 Idealist",i,"iv"),("✅","改革宗综合读法",r,"rv")]
    return '<div class="vgrid">'+"".join(f'<div class="vcell {c} glass reveal"><b>{a} {b}</b><p>{md(t)}</p></div>' for a,b,t,c in rows)+'</div>'

def section_head(s, cs):
    chips="".join(f'<a class="chip" href="#ch{c["c"]}" style="--c:{s["col"]}"><span>{c["ic"]}</span>第{c["c"]}章<small>{esc(c["kw"])}</small></a>' for c in cs)
    return (f'<section class="secblk" style="--gc:{s["col"]}"><h2 id="{s["id"]}" class="ep-h"><span class="ei">{s["ic"]}</span>{s["n"]} · {s["t"]} <small>启 {s["r"]} 章</small></h2>'
            f'<div class="ep-banner glass reveal"><p class="core">💎 {md(s["core"])}</p><div class="two"><div class="card"><h4>⏳ 时间跨度</h4><p>{md(s["span"])}</p></div><div class="card"><h4>🏁 结尾落点</h4><p>{md(s["end"])}</p></div></div><div class="chips">{chips}</div></div>'
            f'<h3 id="{s["id"]}-v">👁️ 四种解经视角 + 改革宗读法</h3>{views(s["id"])}</section>')

def chapter(c, col):
    cn = c["c"]
    i = f'ch{cn}'
    hards = "".join(f'<details class="hardq"><summary>⚠️ {md(q)}</summary><p>{md(a)}</p></details>' for q,a in c["hard"])
    confs = "".join(cq(x) for x in c["conf"])
    apps = "".join(f'<li>{md(a)}</li>' for a in c["app"])
    ol = "".join(f'<li><b>{esc(r)}</b> {md(t)}</li>' for r,t in c["ol"])
    fulltxt = rcuv.chapter_html(cn)
    par_html = ""
    if cn in PAR_COMM:
        items = "".join(
            f'<div class="pc-it"><b>{esc(rng)}</b><p>{md(txt)}</p></div>'
            for rng, txt in PAR_COMM[cn]
        )
        par_html = f'<div class="card glass parcomm"><h4>📝 逐段注释（重点章深读）</h4><div class="pc-list">{items}</div></div>'
    cov_txt = COV_THEO[cn]
    cov_html = f'<div class="card glass covcard"><h4>💜 圣约神学（欧陆改革宗视角）</h4><p>{md(cov_txt)}</p></div>'
    return f'''<section class="ep chap" id="{i}" style="--gc:{col}">
<h3 id="{i}-t" class="ch-h"><span class="cn">{cn}</span><span class="ei">{c["ic"]}</span>第{cn}章 · {esc(c["t"])}</h3>
{fulltxt}
<div class="ep-banner glass reveal"><div class="kwbox"><span class="kwl">钥字</span><span class="kw">{esc(c["kw"])}</span></div><p class="core">📌 {md(c["sum"])}</p>{verse_card(c["kv"])}</div>
<h4 class="sub4">📐 结构</h4>{sbar(c["ol"])}<ol class="outline">{ol}</ol>
<div class="two"><div class="card glass otbg"><h4>📜 旧约背景（点按经文出处）</h4><p>{md(c["ot"])}</p></div><div class="card glass bt"><h4>🔎 解经与圣经神学</h4><p>{md(c["ex"])}</p></div></div>
{par_html}
{cov_html}
<div class="two"><div class="card glass"><h4>⚠️ 难点（点开看改革宗解答）</h4>{hards}</div><div class="card glass"><h4>🌱 应用</h4><ul class="apps">{apps}</ul></div></div>
<h4 class="sub4">📘 信条对照（CCI 逐字）</h4><div class="confs">{confs}</div>
<div class="flip wide" tabindex="0" role="button" aria-label="翻转记忆卡"><div class="fi-in"><div class="ff"><span>🧠 第{cn}章记忆钩</span><b>{esc(c["t"])}</b><em>点按翻转</em></div><div class="fb"><p>{md(c["mn"])}</p></div></div></div>
</section>'''

def sec_page(pairs, intro):
    b=[f'<div class="intro2 glass reveal"><p>{md(intro)}</p></div>']
    for s,cs in pairs:
        b.append(section_head(s,cs)); b.extend(chapter(c,s["col"]) for c in cs)
    return "".join(b)

def mindtree():
    """v7 交互式径向 SVG 思维导图（中心节点 → 7 段渐进平行 → 22 章可点按展开/直达）。"""
    W, H = 960, 560
    cx, cy = W / 2, H / 2
    R1 = 175  # section ring radius
    R2 = 258  # chapter outer arc radius
    lines = []
    sec_nodes = []
    ch_nodes = []
    panels = []

    for idx, (s, cs) in enumerate(SECS):
        # 7 sections around full circle, starting from top (-90 deg)
        ang = -math.pi / 2 + idx * (2 * math.pi / 7)
        sx = cx + R1 * math.cos(ang) * 1.48
        sy = cy + R1 * math.sin(ang) * 0.98
        # Curved bezier link from center to section
        mx = cx + (sx - cx) * 0.45
        my = cy + (sy - cy) * 0.55
        lines.append(
            f'<path class="mm-edge" data-sec="{s["id"]}" d="M{cx:.1f},{cy:.1f} Q{mx:.1f},{my:.1f} {sx:.1f},{sy:.1f}" '
            f'stroke="{s["col"]}" stroke-width="3" fill="none" opacity="0.65"/>'
        )
        # Chapter pill nodes fanned near each section
        n_c = len(cs)
        for j, c in enumerate(cs):
            spread = (j - (n_c - 1) / 2) * 0.19
            ca = ang + spread
            kx = cx + R2 * math.cos(ca) * 1.56
            ky = cy + R2 * math.sin(ca) * 1.01
            # Clamp inside viewBox
            kx = max(48, min(W - 48, kx))
            ky = max(28, min(H - 28, ky))
            lines.append(
                f'<line class="mm-subedge" data-sec="{s["id"]}" x1="{sx:.1f}" y1="{sy:.1f}" x2="{kx:.1f}" y2="{ky:.1f}" '
                f'stroke="{s["col"]}" stroke-width="1.6" stroke-dasharray="3 3" opacity="0.5"/>'
            )
            ch_nodes.append(
                f'<a class="mm-ch" data-sec="{s["id"]}" href="{s["pg"]}#ch{c["c"]}" aria-label="第{c["c"]}章 {esc(c["t"])}">'
                f'<rect x="{kx-36:.1f}" y="{ky-13:.1f}" width="72" height="26" rx="13" fill="var(--bg2)" stroke="{s["col"]}" stroke-width="1.8"/>'
                f'<text x="{kx:.1f}" y="{ky+4:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--fg)">{c["ic"]} {c["c"]}章</text>'
                f'</a>'
            )
        sec_nodes.append(
            f'<g class="mm-sec{" on" if idx==0 else ""}" data-sec="{s["id"]}" tabindex="0" role="button" aria-label="{esc(s["n"])} {esc(s["t"])}">'
            f'<rect x="{sx-68:.1f}" y="{sy-24:.1f}" width="136" height="48" rx="16" fill="var(--bg2)" stroke="{s["col"]}" stroke-width="2.8"/>'
            f'<text x="{sx:.1f}" y="{sy-3:.1f}" text-anchor="middle" font-size="13.5" font-weight="800" fill="var(--fg)">{s["ic"]} {esc(s["n"])}</text>'
            f'<text x="{sx:.1f}" y="{sy+15:.1f}" text-anchor="middle" font-size="11.5" fill="{s["col"]}">启 {esc(s["r"])} · {esc(s["t"])}</text>'
            f'</g>'
        )
        # Detail panel for each section (shown when clicked)
        ch_links = "".join(
            f'<a class="mm-pill" href="{s["pg"]}#ch{c["c"]}" style="--c:{s["col"]}">{c["ic"]} 第{c["c"]}章：{esc(c["t"])} <small>{esc(c["kw"])}</small></a>'
            for c in cs
        )
        panels.append(
            f'<div class="mm-panel{" on" if idx==0 else ""}" data-sec="{s["id"]}" style="--gc:{s["col"]}">'
            f'<div class="mm-ph"><b>{s["ic"]} {esc(s["n"])}（启 {esc(s["r"])}）：{esc(s["t"])}</b>'
            f'<a class="mm-go" href="{s["pg"]}#{s["id"]}">进入本段深读 ↗</a></div>'
            f'<p class="mm-core">{md(s["core"])}</p>'
            f'<div class="mm-pills">{ch_links}</div></div>'
        )

    svg = (
        f'<svg class="mm-svg" viewBox="0 0 {W} {H}" role="img" aria-label="启示录 22 章七段渐进平行交互式思维导图">'
        f'<g class="mm-edges">{"".join(lines)}</g>'
        f'<g class="mm-chs">{"".join(ch_nodes)}</g>'
        f'<g class="mm-secs">{"".join(sec_nodes)}</g>'
        f'<g class="mm-root">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="58" fill="var(--bg2)" stroke="var(--gold)" stroke-width="3.5"/>'
        f'<text x="{cx:.1f}" y="{cy-8:.1f}" text-anchor="middle" font-size="22">🌅</text>'
        f'<text x="{cx:.1f}" y="{cy+14:.1f}" text-anchor="middle" font-size="15" font-weight="900" fill="var(--gold)">启示录 22 章</text>'
        f'<text x="{cx:.1f}" y="{cy+32:.1f}" text-anchor="middle" font-size="11" fill="var(--mut)">七段渐进平行</text>'
        f'</g></svg>'
    )
    return (
        f'<div class="mm-wrap glass reveal" id="mindmap">'
        f'<p class="mm-hint">💡 点按图中任意段落节点可切换下方章节速览；点按外圈章号直接跳转至该章深读。</p>'
        f'{svg}'
        f'<div class="mm-panels">{"".join(panels)}</div>'
        f'</div>'
    )
