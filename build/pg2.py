# -*- coding: utf-8 -*-
import json, re
from modules import beat_hymn
from common import md, esc, cq, cx, wq, verse_card, vtext, VER, DATE, CREEDS, HCQ, QUOTES
from chap import SECS, ALLC, SEC_OF
from churches import CH
from pg1 import tbl, flow, Raw
import geo
import iconmap as MM
I_BELONG="/books/i-belong/19"
# ───────────── 结构·解经
def parallel_svg():
    W,H=1000,470; x0,x1=200,930
    s=[f'<figure class="paral glass reveal"><svg viewBox="0 0 {W} {H}" role="img" aria-label="渐进平行结构图">',
       f'<line x1="{x0}" y1="30" x2="{x0}" y2="{H-40}" stroke="#f5b942" stroke-width="3" stroke-dasharray="6 6"/><line x1="{x1}" y1="30" x2="{x1}" y2="{H-40}" stroke="#3fd39a" stroke-width="3" stroke-dasharray="6 6"/>',
       f'<text x="{x0}" y="{H-12}" text-anchor="middle" font-size="18" fill="#f5b942">✝️ 第一次降临·升天</text><text x="{x1-10}" y="{H-12}" text-anchor="end" font-size="18" fill="#3fd39a">再来·审判 👑</text>']
    for i,(sec,cs) in enumerate(SECS):
        y=60+i*54; xs=x0 if i!=3 else x0-55; w=(x1-xs)
        s.append(f'<g class="pbar" style="--d:{i*0.25}s"><text x="8" y="{y+6}" font-size="17" fill="currentColor">{sec["ic"]} {sec["n"]}</text>'
                 f'<rect x="{xs}" y="{y-14}" width="{w}" height="26" rx="13" fill="{sec["col"]}" opacity="{0.35+i*0.08:.2f}"/>'
                 f'<text x="{xs+14}" y="{y+5}" font-size="15" fill="#fff" font-weight="700">启 {sec["r"]}：{sec["t"]}</text>'
                 f'<circle cx="{x1}" cy="{y-1}" r="9" fill="#fff" stroke="{sec["col"]}" stroke-width="4"/></g>')
    s.append('</svg><figcaption>七段异象像七次「重播」，每段都覆盖从基督第一次降临到再来的整个时期，并都以末日审判或得胜收尾；后面的段落越来越深入、越来越接近终局（渐进）。第4段（12章）从基督降生（甚至更早的属灵争战）讲起，所以起点更早。（依 Hendriksen《得胜有余》的七段划分）</figcaption></figure>')
    return "".join(s)
SEVENS=[("1","白马：骑者出去胜了又要胜","雹与火掺血：地⅓烧了","地：恶毒的疮"),("2","红马：从地上夺去太平","烧着的大山扔在海：海⅓变血","海：血，海中活物都死"),
        ("3","黑马：天平，饥荒","茵陈星：江河⅓变苦","江河：变血"),("4","灰马：死亡与阴间，¼","日月星⅓黑暗","日头：烤人"),
        ("5","祭坛下殉道者的灵魂：等候伸冤","无底坑：蝗虫（第一祸）","兽的座位：国就黑暗"),("6","大地震、天象：羔羊忿怒的大日","幼发拉底：马军二万万（第二祸）","幼发拉底干了：哈米吉多顿"),
        ("7","静默 → 引出七号","国度成了主和基督的国（第三祸）","「成了！」大地震、巴比伦倾倒")]
NUMS=[("3½","四十二个月 = 1260 天 = 一载二载半载（但7:25）：逼迫有限期、被缩短的教会时期"),("4","地的四方、四风、四活物：全地、受造界"),("7","完全（神的工作）：七灵、七灯台、七印号碗"),("6 / 666","不完全、仿冒的完全：一再差一点 = 人的数目（13:18）"),("10","全部、完满的量：十角、十日患难（2:10）"),("12","神的子民：12 支派 × 12 使徒"),("144,000","12 × 12 × 1000：神全体子民，一个也不少"),("1000","10³ 完满的长时期：基督作王的整个时期"),("⅓、¼","部分审判：警告性，尚有悔改机会")]
SYMB=[("👑 宝座","神的主权（47 次）"),("🐑 羔羊","被杀而得胜的基督（29 次）"),("🐉 龙","撒但（12:9）"),("🌊 海兽","逼迫的国家权力"),("🐏 地兽 / 假先知","假宗教与宣传"),("👸 大淫妇","属世诱惑（经济、文化）"),("👰 新妇","教会"),("🕯️ 灯台","作见证的教会（1:20）"),("⭐ 星","教会的使者"),("✍️ 印记（额上）","归属与效忠：神的名 vs 兽的名"),("🌈 虹","挪亚之约的信实"),("🤍 白色","得胜、圣洁、义"),("🔴 朱红/紫","帝国奢华"),("🌊 海","混乱与邪恶的源头（21:1 不再有）"),("🏙️ 巴比伦","属世之城（罗马 → 历代）"),("🏛️ 新耶路撒冷","神同在的子民本身")]
BEAT=[("1:3","念、听、遵守这书上预言的"),("14:13","在主里面而死的"),("16:15","儆醒、看守衣服的"),("19:9","被请赴羔羊之婚筵的"),("20:6","在头一次复活有分的"),("22:7","遵守这书上预言的"),("22:14","洗净自己衣服的")]
HYM=[("4:8","四活物","圣哉！圣哉！圣哉！"),("4:11","24 长老","创造主配得荣耀"),("5:9-10","新歌","羔羊配拿书卷，用血买人"),("5:12-14","千千万万天使与万物","被杀的羔羊配得权柄……"),("7:10-12","无数的人","救恩归于神和羔羊"),("11:15-18","天上大声","世上的国成了主和基督的国"),("12:10-12","天上大声","弟兄胜过龙"),("15:3-4","摩西的歌、羔羊的歌","万世之王啊，你的道途义哉诚哉"),("19:1-8","哈利路亚大合唱","主作王了！羔羊婚娶的时候到了")]
def mviews():
    V=[("amil","✅ 无千禧年（现今实现的千禧年）","#3fd39a","一千年 = 基督升天到再来的现今时期；撒但被捆绑（不能迷惑列国、阻止福音）；圣徒的灵魂与基督在天上作王；末了撒但暂时被释放、最后争战；一次再来、普遍复活、最后审判、新天新地。","奥古斯丁、加尔文、多数欧陆改革宗（Bavinck、Hendriksen、Hoekema、Beale、Venema）",[(0,"升天","#f5b942"),(70,"再来","#3fd39a")],[(0,70,"一千年 = 福音时代","#3fd39a")]),
       ("post","后千禧年","#4fb3ff","福音广传使世界大规模归信，带来一段（字面或象征的）长时期的公义与和平（千禧年），之后基督再来。","Jonathan Edwards、Charles Hodge、B. B. Warfield、多位清教徒；当代有神治派",[(0,"升天","#f5b942"),(85,"再来","#4fb3ff")],[(40,80,"黄金时代","#4fb3ff")]),
       ("hpre","历史前千禧年","#ff9f43","教会经过大灾难，基督再来，义人复活，基督在地上作王一千年，之后撒但被释放、恶人复活、最后审判。","游斯丁、爱任纽（早期教父）；George Ladd",[(0,"升天","#f5b942"),(45,"再来","#ff9f43")],[(48,85,"地上千年国","#ff9f43")]),
       ("dpre","时代论前千禧年","#ff6b8b","教会被提（灾前、秘密）→ 七年大灾难（以色列为中心）→ 基督再来 → 在耶路撒冷作王一千年、重建圣殿 → 最后审判。区分以色列与教会两个百姓。","达秘（1830 年代）、司可福串注圣经、Dallas 神学院",[(0,"升天","#f5b942"),(38,"被提","#ff6b8b"),(50,"再来","#ff6b8b")],[(39,49,"7年","#ff6b8b"),(52,88,"千年国","#ff6b8b")])]
    out=['<div class="mviews">']
    for k,t,c,d,who,pts,bars in V:
        svg=f'<svg viewBox="0 0 400 70" class="mtl"><line x1="10" y1="40" x2="390" y2="40" stroke="currentColor" stroke-width="2" opacity=".5"/>'
        for a,b,l,col in bars: svg+=f'<rect x="{10+a*3.8:.0f}" y="28" width="{(b-a)*3.8:.0f}" height="24" rx="8" fill="{col}" opacity=".55"/><text x="{10+(a+b)/2*3.8:.0f}" y="45" font-size="13" text-anchor="middle" fill="currentColor">{l}</text>'
        for a,l,col in pts: svg+=f'<circle cx="{10+a*3.8:.0f}" cy="40" r="7" fill="{col}"/><text x="{10+a*3.8:.0f}" y="18" font-size="13" text-anchor="middle" fill="currentColor">{l}</text>'
        svg+='<text x="390" y="66" font-size="12" text-anchor="end" fill="currentColor" opacity=".7">新天新地 →</text></svg>'
        out.append(f'<div class="mv glass reveal{" mine" if k=="amil" else ""}" style="--gc:{c}"><b>{t}</b>{svg}<p>{md(d)}</p><small>代表：{who}</small></div>')
    return "".join(out)+'</div>'
def structure():
    b=[MM.for_structure(),'<div class="intro2 glass reveal"><p>'+md("读启示录最常见的错误，是把它当成按时间先后排列的「未来新闻」。本页先说明全书的**结构**，再比较四种**解经学派**与四种**千禧年观点**，最后整理数字与象征的「词典」。本站采用改革宗常见的**渐进平行法**（progressive parallelism）与**无千禧年**立场，同时公平呈现其他观点。")+'</p></div>']
    b.append('<h2 id="t1">一、作者自己给的大纲：启1:19</h2>'+verse_card("启1:19")+tbl(["","经文","内容"],[("「所看见的」","第1章","人子在灯台中间的异象"),("「现在的事」","第2–3章","七个教会的现况"),("「将来必成的事」","第4–22章","从天上的视角看整个教会时代直到终局")])+'<p class="note">注意：「将来」是从约翰的时代说的，并不等于「我们这个时代之后才开始」。4:1「以后必成的事」引用但2:28-29，意思是「末后的日子」已经开始。</p>')
    b.append('<h2 id="t2">二、渐进平行：七段异象</h2>'+parallel_svg())
    b.append('<h3 id="t2b">🔍 证据：每段都走到终点</h3>'+tbl(["段落","结尾经文","终局的标志"],[("1：灯台（1–3）","启3:21","得胜者与基督同坐宝座"),("2：七印（4–7）","启6:12-17；7:15-17","羔羊忿怒的大日；不再饥渴，神擦去眼泪"),("3：七号（8–11）","启11:15-18","世上的国成了基督的国；审判死人的时候到了"),("4：争战（12–14）","启14:14-20","人子收割庄稼与葡萄"),("5：七碗（15–16）","启16:17-21","「成了！」大城裂为三段，海岛山岭都不见了"),("6：巴比伦（17–19）","启19:11-21","白马骑士再来，兽与假先知被扔进火湖"),("7：千年与新天新地（20–22）","启20:11–22:5","白色大宝座，新天新地")]))
    b.append(f'<div class="callout key-c">{md("**关键证据**：天地的终结在 6:14（天就挪移，山岭海岛都被挪移离开本位）、16:20（海岛都逃避，众山也不见了）、20:11（天地都逃避，再无可见之处）出现了三次——如果全书是单一直线，宇宙就毁灭了三次。所以它们是**同一件事从不同角度的重复**。")}</div>')
    b.append('<h3 id="t2c">🪞 两大部分：表面的争战与幕后的争战</h3><div class="two"><div class="card glass"><h4>第1–11章：教会 vs 世界</h4><p>'+md("教会（灯台）受世界逼迫；神用印与号保护并警告。**看得见**的层面。")+'</p></div><div class="card glass"><h4>第12–22章：基督 vs 撒但</h4><p>'+md("揭开幕后：龙、两兽、巴比伦——世界背后的属灵势力，以及它们的结局（按出场的**相反次序**被消灭：巴比伦 18 → 兽与假先知 19 → 龙 20）。")+'</p></div></div>')
    b.append(MM.for_structure_sevens())
    b.append('<h2 id="t3">三、七印 · 七号 · 七碗对照</h2>'+tbl(["#","📜 七印（4–7）","📯 七号（8–11）","🏺 七碗（15–16）"],SEVENS,"sev",wide=True,row_ids=[f"sev-{i}" for i in range(1,8)])+'<div class="chips">'+"".join(f'<span class="chip" style="--c:{c}"><span>{i}</span>{t}<small>{d}</small></span>' for i,t,d,c in [("📜","印","¼：灾难的起头、教会受苦","#f5b942"),("📯","号","⅓：警告，呼召悔改","#4fb3ff"),("🏺","碗","全部：最后的忿怒","#ff6b6b")])+'</div>')
    b.append('<h3 id="t3b">🐸 号与碗 = 新的出埃及十灾</h3>'+tbl(["号/碗","对象","出埃及记的灾"],[("第1","地","第七灾：雹与火（出9）；第六灾：疮（出9）"),("第2","海","第一灾：水变血（出7）"),("第3","江河泉源","第一灾：水变血"),("第4","日月星","第九灾：黑暗（出10）"),("第5","无底坑/兽的国","第八灾：蝗虫；第九灾：黑暗"),("第6","幼发拉底河","青蛙（出8）；过红海/约旦河（河水干了）"),("第7","空中","雹、雷轰（出9）；西奈山震动（出19）")]))
    b.append(MM.for_structure_views())
    b.append('<h2 id="t4">四、四大解经学派</h2>'+tbl(["学派","核心主张","优点","问题"],[("⏮️ 过去派 Preterist","大部分预言在主后 70 年（耶路撒冷陷落）或罗马帝国时期已应验","重视原读者处境（「必要快成」）","使书对后世教会失去预言力；完全过去派甚至否认将来的再来（异端）"),("📜 历史派 Historicist","按时间顺序预言从使徒到再来的教会史（宗教改革者常把兽视为教皇）","承认书涉及整个教会史","各家对应的事件互不一致，不断随时代改写"),("⏭️ 未来派 Futurist","第4–22章大多是将来大灾难时期的事","重视再来和终局的真实","使书对原读者几乎无用；时代论的两个百姓之分"),("💡 理想派 Idealist","描述善恶争战的永恒原则，不指具体事件","适用于各时代","忽略真实的历史终点与具体的再来"),("✅ 折衷的理想派（改革宗常见）","**象征描述整个教会时代的属灵争战**，有一世纪的处境，也指向真实的终局","兼顾原读者、历代教会与终末","需要扎实的旧约背景与象征训练")]))
    b.append('<h3 id="t4b">👁️ 各段一览：四派怎么读</h3>'+tbl(["段落","过去派","历史派","未来派","理想派","改革宗"],[[f'{s["ic"]} {s["n"]}']+list(__import__("churches").VIEWS[s["id"]]) for s,_ in SECS],"vw"))
    b.append('<h2 id="t5">五、千禧年：四种观点</h2>'+mviews())
    b.append('<p>CCI 刊出的《我属于》（James Visscher 著）在讲解海德堡要理问答第19主日时，比较了这些观点并作出结论：</p>'+cx(I_BELONG,"关于千禧年的这三种观点我们就简单地讲到这里。哪一种观点是正确的呢？这三种观点都一直有，而且现在仍有追随者，所以在评估和判断时，我们要谨慎。尽管如此，我们的信经信条似乎更倾向于最后一种(《比利时信条》第 37条)。后千禧年派认为，福音光传会使全世界的人归信基督，这一观点与很多圣经经文不符，因为圣经预言说，末世的时候世人越来越不敬虔。前千禧年派认为，基督会先悄悄地再来，然后在耶路撒冷作王，这种说法也很难自圆其说，它太拘泥于字面意义。所以，我们只剩下无千禧年派的观点，它虽然不是没有难点，但看起来最符合圣经的指示。","《我属于》第19主日"))
    b.append(cx(I_BELONG,"无千禧年派\n 认为没有字面意义上的一千年作王时期；这个数字指的是基督升天和他再来之间的那段时间。","《我属于》第19主日 · 争议"))
    b.append('<h3 id="t5b">🧭 为什么改革宗认信倾向无千禧年？</h3><div class="why3">'+"".join(f'<div class="w3 glass reveal"><span>{a}</span><b>{c}</b><p>{md(d)}</p></div>' for a,c,d in [("1️⃣","一次再来","BC 37 只讲**一次**有形的再来，随即复活与审判，没有两阶段。"),("2️⃣","一次复活","{{约5:28-29}}：「时候要到，凡在坟墓里的，都要听见他的声音，就出来」——善恶同时复活。"),("3️⃣","撒但现今被捆绑","{{太12:29}}：基督先捆绑壮士；{{启20:3}}「不得再迷惑列国」= 福音得以传遍万国。"),("4️⃣","平行结构","20:7-10 的争战 = 16:14 = 19:19 的同一场最后争战（都有冠词「那争战」）。"),("5️⃣","一个百姓","没有在千年国中恢复的「以色列与献祭」，因为基督已一次献上（来10）。")])+'</div>')
    b.append(cq(("bc",37,"最后，我们相信，正如圣经所说的，当主所定的那日子、那时辰来到时——那日子、那时辰无人知道，当被选的人数添满时，我们的主耶稣基督将在大荣耀和威严中，有形有体地从天降临，正如他升天时那样（徒1:11）。")))
    b.append(MM.for_structure_symb())
    b.append('<h2 id="t6">六、数字与象征词典</h2><div class="nums">'+"".join(f'<div class="num glass reveal"><b>{a}</b><p>{md(d)}</p></div>' for a,d in NUMS)+'</div>')
    b.append('<div class="symb">'+"".join(f'<div class="sy reveal"><b>{a}</b><span>{d}</span></div>' for a,d in SYMB)+'</div>')
    b.append('<div class="callout hard-c">'+md("!!144,000 是不是字面的犹太人数目？!! CCI 疑难解答的回答：")+'</div>'+cx("/faq","启示录7：4-7节的经文是不能照字面解释的。各支派如此详细平均的数目---“一万两千”是一个象征性的数字，它说明神子民人数的完全。","CCI 疑难解答"))
    b.append('<h2 id="t7">七、解经八原则</h2><ol class="principles">'+"".join(f'<li class="reveal">{md(x)}</li>' for x in ["**以经解经**：先问旧约怎么用这个象征（BC 7：圣经是完全的准则）。","**听见 vs 看见**：约翰「听见」狮子，「看见」羔羊（5:5-6）；「听见」十四万四千，「看见」无数的人（7:4,9）——同一实体的两个面向。","**象征优先**：书一开始就说是「指示」（1:1，原文 *esēmanen* 与「记号」同字根）。","**原读者能懂**：任何解释都必须对第一世纪七教会有意义。","**结构决定次序**：平行而非直线。","**基督中心**：每一段都回到宝座与羔羊。","**不猜日期**：「那日子、那时辰无人知道」（BC 37）。","**在敬拜中读**：「念这书上预言的和那些听见又遵守其中所记载的，都是有福的」（1:3）。"])+'</ol>')
    b.append(MM.for_structure_beats())
    b.append('<h2 id="t8">八、七福与九首天上颂歌</h2>'+beat_hymn())
    b.append('<h3 id="t8b">⚠️ 历史一瞥：教皇是敌基督吗？</h3><p>'+md("宗教改革时期的信条常把「敌基督」与罗马教皇的职分联系起来，例如威斯敏斯特信仰告白原版第25章第6节（1903 年美国长老会修订时删去此句）：")+'</p>'+wq('wcf',25,6)+'<p class="note">'+md("三项联合信条没有这样的条文。改革宗解经家（如 Hendriksen）通常把「兽」理解为历代逼迫教会的政权与假宗教，末了有极致的显现（{{帖后2:3-4}}），而不把某一个职位等同于启示录的兽。")+'</p>')
    from chap_extra import GLOSSARY
    cats = []
    for _, _, cat, _ in GLOSSARY:
        if cat not in cats: cats.append(cat)
    gbtns = '<button type="button" class="gf on" data-gc="all">全部 ('+str(len(GLOSSARY))+')</button>' + "".join(
        f'<button type="button" class="gf" data-gc="{esc(cat)}">{esc(cat)}</button>' for cat in cats
    )
    gcards = "".join(
        f'<article class="gterm glass" data-gc="{esc(cat)}"><header><b>{esc(zh)}</b><small>{esc(en)}</small><span class="gtag">{esc(cat)}</span></header><p>{md(defn)}</p></article>'
        for zh, en, cat, defn in GLOSSARY
    )
    b.append(f'<h2 id="t7">七、核心术语表（Glossary）</h2><p class="note">收录启示录与欧陆改革宗末世论/圣约神学常见专词，支持按分类或关键字即时筛选。</p><div class="gtools"><input id="glossq" type="search" placeholder="筛选术语（如：无千禧年、宗主条约、666）…" aria-label="筛选术语"><div class="gfilters" role="group" aria-label="术语分类">{gbtns}</div></div><div class="ggrid" id="glossgrid">{gcards}</div>')
    return "".join(b)
# ───────────── 七教会页
def church_cards():
    b=[]
    for c in CH:
        b.append(f'''<article class="church glass reveal" id="c-{c["k"]}" style="--gc:{c["col"]}"><header><span class="ci">{c["ic"]}</span><h3 id="cc-{c["k"]}">{c["n"]} <small>{c["en"]} · {esc(c["ref"])}</small></h3></header>
<div class="cgrid"><div class="cmap">{geo.mini(c["k"])}<small>📍 今：{esc(c["today"])}</small></div><div class="cbg"><h4>🏛️ 城市背景</h4><p>{md(c["bg"])}</p></div></div>
<div class="letter7"><div class="l7 t"><b>👤 基督的自称</b><span>{esc(c["title"])}</span></div><div class="l7 p"><b>👍 称赞</b><span>{esc(c["praise"])}</span></div><div class="l7 r"><b>⚠️ 责备</b><span>{esc(c["rebuke"])}</span></div><div class="l7 e"><b>📣 劝勉</b><span>{esc(c["ex"])}</span></div><div class="l7 w"><b>🏆 应许</b><span>{esc(c["promise"])}</span></div></div>
{verse_card(c["kv"])}<p class="capp">🌱 {md(c["app"])}</p></article>''')
    return '<div class="churches">'+"".join(b)+'</div>'
def churches_intro():
    b=[MM.for_churches(),'<h2 id="cv">🕯️ 七教会总览</h2>']
    b.append('<h3 id="cv1">✉️ 七封书信的七重格式</h3>'+flow(["**收信人**：「写信给……教会的使者」","**基督的自称**：取自第1章的异象","**「我知道你的行为」**：称赞","**责备**：「然而有一件事我要责备你」","**劝勉/警告**：悔改、持守","**「圣灵向众教会所说的话，凡有耳的就应当听」**"],"**给得胜者的应许**：都在 21–22 章实现"))
    b.append('<h3 id="cv2">📊 七教会对照表</h3>'+tbl(["教会","称赞","责备","应许（在新天新地实现）"],[(Raw(f'<a href="#c-{c["k"]}">{c["ic"]} {esc(c["n"])}</a>'),c["praise"],c["rebuke"],c["promise"]) for c in CH],"cmpch"))
    b.append('<div class="two"><div class="card glass"><h4>🔄 交错结构（A-B-C-B-A）</h4><p>'+md("**以弗所**（有危险：失去灯台） · **士每拿**（无责备） · **别迦摩、推雅推喇、撒狄**（混合：有好有坏） · **非拉铁非**（无责备） · **老底嘉**（几乎全是责备）。中间三封的问题最复杂——妥协。")+'</p></div><div class="card glass"><h4>🔁 应许的实现</h4><p>'+md("生命树（2:7 → 22:2）；第二次死（2:11 → 20:14）；新名（2:17 → 22:4）；晨星（2:28 → 22:16）；生命册（3:5 → 21:27）；新耶路撒冷（3:12 → 21:2）；宝座（3:21 → 22:3-5）。")+'</p></div></div>')
    return "".join(b)
