# -*- coding: utf-8 -*-
import json, re
from modules import preach_apps
import iconmap as MM
from common import md, esc, cq, cx, wq, verse_card, vtext, VER, DATE, CREEDS, HCQ, QUOTES, strip
from chap import SECS, ALLC, SEC_OF
from pg1 import tbl, flow
from p_creed import recite
CCI_HC="/books/book-of-praise/confessions/heidelberg-catechism"; CCI_BC="/books/book-of-praise/confessions/the-belgic-confession"; CCI_CD="/books/book-of-praise/confessions/canons-of-dort"
_J={k:json.load(open(f"/workspace/cci/{f}.json")) for k,f in [("hc","heidelberg"),("bc","belgic"),("cd","dort")]}
def intro_paras(k): return [x for x in _J[k]["intro"].split("\n") if x.strip()]
# ───────────── 教义
T=[("d1","👑","神的主权与护理","第4章是全书的中心：在罗马皇帝自称「主与神」的时代，约翰看见**天上的宝座**。所有的印、号、碗都**从宝座发出**；连撒但与兽的权柄也是「被赐给」的（{{启13:5}}，「赐给」在13章出现多次）。","启4–5；6:1-8；13:5-7；17:17",[("bc",13,"神的护理这一教义给了我们不可言喻的安慰，因为我们从此教义中得知"),("hc",28)],None),
   ("d2","🐑","基督：先知、祭司、君王","启示录是「**耶稣基督的启示**」（1:1）：他是诚实作见证的（先知）、用血洗净我们的（祭司）、世上君王的元首（君王）——**三重职分**都在 1:5-6 出现。","启1:5-6；5:5-10；19:11-16",[("hc",31),("hc",51)],('wsc',26)),
   ("d3","⛪","教会：受苦、作见证、得胜","教会是**灯台**（1:20）、**两个见证人**（11）、**妇人**（12）、**新妇**（19；21）。她的得胜方式是羔羊的方式：「羔羊的血和自己所见证的道」（{{启12:11}}）。真教会与假教会（巴比伦/淫妇）的分别贯穿全书。","启1:20；2–3；11:3-13；12；19:7-8；21:9-14",[("hc",54),("bc",29,"真教会的标志如下：她宣讲纯正的福音；她按照基督当初设立圣礼的样式施行圣礼；她为纠正错误、刑罚罪恶而执行教会纪律。")],('wcf',25,1)),
   ("d4","🐉","撒但、敌基督与属世权势","龙、海兽、地兽构成**仿冒的三一**；兽「似乎受了死伤」仿冒羔羊的复活。启示录教导基督徒尊重政权（参罗13），但当国家要求敬拜时，就成为兽。","启12–13；17；19:19-21；20:1-10",[("bc",36,"此外，每个人，无论他是什么身份、地位，处于何种境遇，都当顺服执政掌权的，向他们纳税，尊敬他们，并在不违反圣经的一切事上顺服他们。"),("hc",32)],None),
   ("d5","🛡️","圣徒的坚忍与蒙保守","受印的人在审判中蒙保守（7:3），名字记在**羔羊的生命册**上（13:8；21:27）；圣徒的忍耐就在这里（14:12）。神的保守与人的忍耐并行。","启3:10；7:1-8；13:8；14:12；17:14",[("dort",5,15,"然而，基督的新妇（教会）却视之为无价之宝，始终挚爱着它，并坚定地为之辩护；而其计划不可抗拒、其势不可阻挡的神，会确保教会继续如此行。"),("hc",1)],('wcf',17,1)),
   ("d6","🕊️","死后：居间状态","祭坛下的灵魂（6:9-11）「在主里面而死的人有福了」（14:13）：信徒死后灵魂立即与基督同在，有意识地安息与等候，并没有「灵魂睡觉」或炼狱。","启6:9-11；7:9-17；14:13；20:4",[("hc",57)],('wcf',32,1)),
   ("d7","⚖️","再来与最后审判","一次、有形、荣耀的再来（1:7；19:11）；白色大宝座前「照他们所行的受审判」（20:12）。对信徒是安慰，对逼迫者是可怕的。","启1:7；6:16-17；14:14-20；19:11-21；20:11-15；22:12",[("bc",37),("hc",52)],('wcf',33,1)),
   ("d8","🌅","复活与新天新地","不是灵魂逃离物质世界，而是**身体复活**与**万物更新**（21:5「我将一切都更新了」）。神的帐幕在人间——圣约的完成。","启20:4-6,13；21:1–22:5",[("hc",58),("dort",3,8,"此外，他诚挚地应许将永生和灵魂的安息赐给所有到他面前且信他的人。")],('wsc',38)),
   ("d9","🔥","地狱与永刑","火湖、第二次的死（20:14；21:8）：圣经对永刑的严肃教导。神的公义在审判中被赞美（16:5-7；19:1-2）。","启14:9-11；16:5-7；19:1-3；20:10-15；21:8",[("dort",3,7,"至于那些没有得此恩典的人，我们应该像使徒约翰一样，赞美神所行的审判严厉而又公义，决不应该好奇地窥探隐秘之事。")],('wcf',33,2)),
   ("d10","🙏","敬拜与祷告：愿你的国降临","全书充满敬拜；圣徒的祷告像香（5:8；8:3-4），神用审判回应「伸冤」的祷告（6:10 → 8:5）。全书以「主耶稣啊，我愿你来」（22:20）结束——这就是主祷文第二个祈求。","启5:8；8:3-5；19:10；22:8-9,17,20",[("hc",123),("hc",117,"第一，我们必须为神所吩咐我们祈求的一切事，真心地呼求那位在圣经中启示自己的独一真神。")],('wcf',33,3))]
def doctrine():
    b=[MM.for_doctrine(), '<div class="dmap glass reveal"><div class="dm-c">🌅 启示录教义<br><small>十大主题</small></div><div class="dm-r">'+"".join(f'<a href="#{i}" class="dm-n" style="--i:{k}">{ic} {t}</a>' for k,(i,ic,t,*_) in enumerate(T))+'</div></div>']
    for i,ic,t,s,refs,qs,w in T:
        b.append(f'<h2 id="{i}">{ic} {t}</h2><div class="card glass" data-bk="REV"><p>{md(s)}</p><p class="refs">📖 主要经文：{esc(refs)}</p></div>')
        b.append('<div class="confs">'+"".join(cq(q) for q in qs)+(wq(w[0],*w[1:]) if w and w[0]=='wcf' else (wq(w[0],w[1]) if w else ""))+'</div>')
    b.append('<h2 id="dz">📋 末世教义：三项联合信条 vs 威斯敏斯特</h2>'+tbl(["主题","三项联合信条","威斯敏斯特标准"],[("再来","BC 37：有形有体、大荣耀；HC 52：安慰","WCF 33.1-3；WLC 88"),("死后","HC 57：灵魂立刻被提到基督那里","WCF 32.1；WSC 37；WLC 86"),("复活","HC 57-58；BC 37：与以前的身体联合","WCF 32.2-3；WSC 38；WLC 87"),("审判","BC 37：案卷展开（启20:12）；对选民是喜乐","WCF 33.1-2；WLC 89-90"),("千禧年","未明言；BC 37 的次序与无千禧年一致","未明言；后千禧年与无千禧年者都接受"),("敌基督","未明言","WCF 25.6（原版）：教皇是敌基督"),("语气","**安慰性**（BC 37：「我们极其盼望那日的到来」）","**系统性**、警醒（33.3）")]))
    b.append(wq('wsc',37)+wq('wlc',90))
    b.append(preach_apps())
    return "".join(b)
# ───────────── 三项联合信条
def forms():
    b=[MM.for_forms(), '<div class="intro2 glass reveal"><p>'+md("欧陆改革宗教会以**三项联合信条**（Three Forms of Unity）作为共同认信：**比利时信条**（1561）、**海德堡要理问答**（1563）、**多特信经**（1618–19）。下面先读 CCI 的原文导言（逐字），再做深度对比，并说明为什么需要三份，以及它们怎样读启示录。")+'</p></div>']
    b.append('<h2 id="f1">一、三份文件的身份证</h2><div class="forms3">'+"".join(f'<div class="f3 glass reveal" style="--gc:{c}"><span class="fi">{i}</span><b>{n}</b><small>{y}</small><ul>'+"".join(f'<li>{md(x)}</li>' for x in L)+'</ul></div>' for i,n,y,c,L in [
        ("📗","比利时信条","1561 · 德布利（Guido de Brès）","#3fd39a",["**37 条**，信条体（「我们相信……」）","处境：西班牙腓利二世的逼迫；向政府表明改革宗是守法公民","内容：神、圣经、三一、创造、罪、基督、称义、教会、圣礼、政府、末世","**结尾 = 第37条最后审判**，引启20:12；21:4；22:20"]),
        ("📘","海德堡要理问答","1563 · 乌尔西努、俄利维亚努","#4fb3ff",["**129 问**，分 **52 主日**（一年讲完）","处境：选帝侯腓德烈三世要教导年轻人、统一信仰","结构：**罪 — 救 — 恩**（愁苦、拯救、感恩）","语气：个人、安慰（「我唯一的安慰」）"]),
        ("📕","多特信经","1618–19 · 国际性的多特大会","#ff6b6b",["**五项教义**（第三、四项合并），每项含正面陈述与驳斥错谬","处境：阿米念派「抗辩书」五点","内容：无条件拣选、有限的救赎、全然败坏、不可抗拒的恩典、圣徒蒙保守","语气：精确、牧养（确据与安慰）"])])+'</div>')
    b.append('<h3 id="f1b">📒 CCI 导言（逐字）</h3>')
    for k,p,l in [("bc",CCI_BC,"《比利时信条》CCI 导言"),("hc",CCI_HC,"《海德堡要理问答》CCI 导言"),("cd",CCI_CD,"《多特信经》CCI 导言")]:
        b.append(f'<details class="intro-d glass"><summary>{l}</summary>'+cx(p,"\n".join(intro_paras(k)),l)+'</details>')
    b.append('<h2 id="f2">二、深度对比</h2>'+tbl(["维度","📗 比利时信条","📘 海德堡要理问答","📕 多特信经"],[
        ("年代 / 地点","1561 · 南尼德兰（今比利时）","1563 · 德国普法尔茨（海德堡）","1618–19 · 荷兰多特"),
        ("作者","德布利（1567 殉道）","乌尔西努（28 岁）、俄利维亚努（26 岁）","国际大会（含 27 位外国代表）"),
        ("文体","信条（告白）：「我们相信」","问答：「你……？答：……」","教义法规：正面条文 + 驳斥错谬"),
        ("针对的问题","罗马天主教的逼迫与误解；重洗派","教导下一代；路德宗与改革宗在圣餐上的张力","阿米念主义（恩典与预定）"),
        ("范围","**最全面**：系统神学全貌","**最实用**：信经、十诫、主祷文、圣礼","**最集中**：救恩的源头与确据"),
        ("人称","我们（教会公开的见证）","我（个人的安慰）","教会对争议的判决"),
        ("用途","公开认信、护教","主日下午讲道、要理问答班","圣职人员签署、教义界线"),
        ("末世论","BC 37 完整描述再来与审判","HC 52、57、58：再来与复活的安慰","CD 5：圣徒蒙保守直到末了"),
        ("与启示录","引 启20:12；21:4；22:20","引 启12:10-11；19:11-16；5:9 等","引 启5:9；16:7；22:17；14:12")],"cmp"))
    b.append('<h3 id="f2b">🔵 异同一图</h3><div class="venn glass reveal"><div class="vc v1"><b>比利时信条</b><span>全面系统<br>护教·受逼迫<br>我们相信</span></div><div class="vc v2"><b>海德堡要理问答</b><span>问答·敬虔<br>52 主日<br>唯一的安慰</span></div><div class="vc v3"><b>多特信经</b><span>恩典教义<br>驳斥错谬<br>确据</span></div><div class="vcore">共同：唯独圣经 · 唯独恩典 · 唯独信心 · 唯独基督 · 唯独神的荣耀；三大信经的大公正统</div></div>')
    b.append('<h3 id="f2c">🔁 问题 → 回应</h3>'+flow(["1520s–50s：改教运动在尼德兰遭血腥逼迫 → **比利时信条**（1561）向国王表明信仰","1559–63：普法尔茨需要统一的教导，调和改革宗内部 → **海德堡要理问答**（1563）","1566–74：荷兰各会议采纳两份文件作为合一的基础","1610：阿米念派《抗辩书》挑战恩典教义 → **多特信经**（1619）","多特大会确认三份为「联合信条」，圣职人员必须签署"],"三份文件成为欧陆改革宗教会的合一基础"))
    b.append('<h2 id="f3">三、为什么是三份，而不是一份？</h2><div class="why3">'+"".join(f'<div class="w3 glass reveal"><span>{a}</span><b>{c}</b><p>{md(d)}</p></div>' for a,c,d in [
        ("⏳","历史产生","不是事先设计成一套，而是在 60 年间回应三个不同的危机自然形成，后来被教会一并承认。"),
        ("🎯","三种功能","信条（教会对外宣告）、要理问答（对内教导）、法规（对错误判决）：**宣告 · 教导 · 守护**。"),
        ("🔬","三种深度","比利时信条给全貌，海德堡给心，多特给最难处（预定与恩典）的精确表述。"),
        ("🤝","三个地区","南尼德兰、德国、荷兰（与国际代表）：表明改革宗信仰的国际性与合一。"),
        ("🛡️","互相补足","多特信经把海德堡与比利时信条中已有的恩典教义（如 HC 54、BC 16）在争议中展开，并不添加新教义。")])+'</div>')
    b.append('<h3 id="f3b">🧩 六份文件的地图：三大信经 + 三项联合信条</h3>'+tbl(["层次","文件","作用"],[("大公（全教会）","使徒信经、尼西亚信经、亚他那修信经","三一神与基督位格的大公正统（BC 9 明确接受）"),("改革宗（欧陆）","比利时信条、海德堡要理问答、多特信经","唯独恩典、教会、圣礼的改教认信"),("改革宗（英美，比较）","威斯敏斯特信仰告白、大小要理问答","同一信仰的另一套表述（OPC 等采用）")]))
    b.append('<h2 id="f4">四、三项联合信条怎样读启示录：末世论并读</h2><div class="three">')
    b.append('<div><h4>📗 比利时信条 37：审判的全景</h4>'+cq(("bc",37))+'</div><div><h4>📘 海德堡 52：审判是安慰</h4>'+cq(("hc",52))+'</div><div><h4>📕 多特 第五项 9：确据</h4>'+cq(("dort",5,9))+'</div></div>')
    b.append('<h3 id="f4b">🎙️ 背诵：海德堡要理问答第1问与第52问</h3>'+hcrecite(1)+hcrecite(52))
    b.append('<h2 id="f5">五、与威斯敏斯特标准的比较</h2>'+tbl(["主题","三项联合信条（欧陆）","威斯敏斯特标准（英美）"],[("年代","1561–1619","1643–1648"),("圣约结构","在洗礼、儿女、拣选中运用圣约语言；未单列「行为之约」","WCF 7 明确区分行为之约与恩典之约"),("风格","海德堡：个人、敬拜性","系统、精确、逻辑性强"),("安息日","HC 103：敬拜与安息的属灵意义","WCF 21：主日为基督徒的安息日"),("末世","BC 37 一条完整而带安慰","WCF 32–33 两章，较详细（死后、复活、审判）"),("敌基督","没有条文","WCF 25.6（原版）有条文"),("采用教会","URCNA、CanRC、HRC、PRC 等","OPC、PCA 等")])+'<p class="note">两者在教义实质上一致，差异主要在表述侧重与历史处境。</p>'+wq('wcf',33,3))
    b.append(tfu_fulltext())
    return "".join(b)
def hcrecite(n):
    q=HCQ[n]; ans=strip(q['answer']); qq=strip(q['question'])
    L=[x for x in re.split(r'(?<=[。；！？])',ans) if x.strip()]; QUOTES.append(('hc',n,"".join(L)))
    body="".join(f'<p class="rl"><span class="rn">{i+1}</span><span class="rt">{esc(x)}</span></p>' for i,x in enumerate(L))
    return (f'<article class="recite hc glass" id="r-hc{n}"><header><span class="ric">📘</span><h4>第{n}问：{esc(qq)}</h4><a href="{q["url"]}" target="_blank" rel="noopener">CCI 原文 ↗</a></header>'
            '<div class="rmodes" role="group" aria-label="背诵模式"><button class="on" data-m="read">📖 阅读</button><button data-m="hint">🔤 首字提示</button><button data-m="hide">🙈 遮盖</button><button data-m="big">🔠 大字</button><button class="tts" data-m="tts">🔊 朗读</button></div>'
            f'<div class="rbody">{body}</div></article>')

def _rlines(txt):
    segs = [x.strip() for x in re.split(r'(?<=[。；！？])', txt) if x.strip()]
    return "".join(f'<p class="rl"><span class="rn">{i+1}</span><span class="rt">{esc(x)}</span></p>' for i, x in enumerate(segs))

def _rmodes():
    return '<div class="rmodes" role="group" aria-label="背诵模式"><button type="button" class="on" data-m="read">📖 阅读</button><button type="button" data-m="hint">🔤 首字提示</button><button type="button" data-m="hide">🙈 遮盖</button><button type="button" data-m="big">🔠 大字</button><button type="button" class="tts" data-m="tts">🔊 朗读</button></div>'

def tfu_fulltext():
    out = ['<h2 id="f6">六、三项联合信条全文与五模式背诵（CCI 逐字）</h2>',
           '<p class="note">以下《比利时信条》（37 条）、《海德堡要理问答》（52 主日 / 129 问）与《多特信经》（五项教义，63 条）全文逐字取自 ccifellowship.org《敬拜手册》，点按上方图标记忆地图任意图块可自动展开并跳转至对应条目。每条均支持阅读 / 首字提示 / 遮盖 / 大字 / 朗读五种背诵模式。</p>']

    # 1) Belgic Confession (37 articles)
    bc_items = []
    for a in _J["bc"]["articles"]:
        n = a["number"]
        body = strip(a["text"]).split("\n\n- ")[0].strip()
        paras = [p.strip() for p in body.split("\n\n") if p.strip()]
        rbody = "".join(_rlines(p) for p in paras)
        bc_items.append(
            f'<details class="tfu-item" id="bc-art{n}"><summary>📗 {esc(a["title"])}</summary>'
            f'<article class="recite bc glass" id="r-bc{n}" data-tfu="bc">'
            f'<header><span class="ric">📗</span><h4>{esc(a["title"])}</h4><a href="{a["url"]}" target="_blank" rel="noopener">CCI 原文 ↗</a></header>'
            f'{_rmodes()}<div class="rbody">{rbody}</div></article></details>'
        )
    out.append(f'<h3 id="f6-bc">📗 比利时信条（37 条全文）</h3><details class="tfu-book glass" id="bc-full"><summary>📖 展开《比利时信条》全部 37 条（CCI 逐字 · 含五模式背诵）</summary><div class="tfu-list">{"".join(bc_items)}</div></details>')

    # 2) Heidelberg Catechism (52 Lord's Days / 129 Q&A)
    hc_items = []
    for ld in _J["hc"]["lordsdays"]:
        num = ld["number"]
        qs = ld["questions"]
        qnums = f'第{qs[0]["q"]}–{qs[-1]["q"]}问' if len(qs) > 1 else f'第{qs[0]["q"]}问'
        rparts = []
        for q in qs:
            qq = strip(q["question"]).strip()
            aa = strip(q["answer"]).strip()
            rparts.append(f'<p class="rl rq"><span class="rn">问{q["q"]}</span><span class="rt">{esc(qq)}</span></p>')
            rparts.append(_rlines(aa))
        hc_items.append(
            f'<details class="tfu-item" id="hc-ld{num}"><summary>📘 主日 {num}（{qnums}）</summary>'
            f'<article class="recite hc glass" id="r-hcld{num}" data-tfu="hc">'
            f'<header><span class="ric">📘</span><h4>海德堡要理问答 · 主日 {num}（{qnums}）</h4><a href="{ld["url"]}" target="_blank" rel="noopener">CCI 原文 ↗</a></header>'
            f'{_rmodes()}<div class="rbody">{"".join(rparts)}</div></article></details>'
        )
    out.append(f'<h3 id="f6-hc">📘 海德堡要理问答（52 主日 · 129 问全文）</h3><details class="tfu-book glass" id="hc-full"><summary>📖 展开《海德堡要理问答》全部 52 主日 / 129 问（CCI 逐字 · 含五模式背诵）</summary><div class="tfu-list">{"".join(hc_items)}</div></details>')

    # 3) Canons of Dort (4 sections = 5 Heads of Doctrine)
    hkeys = ["h1", "h2", "h34", "h5"]
    dt_heads = []
    for idx, h in enumerate(_J["cd"]["heads"]):
        hk = hkeys[idx]
        arts_html = []
        for a in h["articles"]:
            an = a["number"]
            body = strip(a["text"]).split("\n\n- ")[0].strip()
            paras = [p.strip() for p in body.split("\n\n") if p.strip()]
            rbody = "".join(_rlines(p) for p in paras)
            arts_html.append(
                f'<details class="tfu-item" id="dort-{hk}-a{an}"><summary>📕 {esc(a["title"])}</summary>'
                f'<article class="recite dt glass" id="r-dort-{hk}-{an}" data-tfu="dt">'
                f'<header><span class="ric">📕</span><h4>{esc(h["title"])} · {esc(a["title"])}</h4><a href="{a["url"]}" target="_blank" rel="noopener">CCI 原文 ↗</a></header>'
                f'{_rmodes()}<div class="rbody">{rbody}</div></article></details>'
            )
        dt_heads.append(
            f'<details class="tfu-head glass" id="dort-{hk}"><summary>📕 {esc(h["title"])}（共 {len(h["articles"])} 条）</summary>'
            f'<div class="tfu-list">{"".join(arts_html)}</div></details>'
        )
    out.append(f'<h3 id="f6-dt">📕 多特信经（五项教义 · 63 条全文）</h3><details class="tfu-book glass" id="dort-full"><summary>📖 展开《多特信经》五项教义全文（CCI 逐字 · 含五模式背诵）</summary><div class="tfu-list">{"".join(dt_heads)}</div></details>')
    return "".join(out)
