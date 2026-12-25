# Playwright QA: overflow + clipped content + header overlap + click/expand + screenshots
import asyncio, json, os, sys, subprocess, time, socket
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=os.path.join(ROOT,"docs"); OUT=os.path.join(ROOT,"build","qa"); os.makedirs(OUT,exist_ok=True)
PAGES=[f for f in sorted(os.listdir(D)) if f.endswith(".html")]
WIDTHS=((360,740),(390,844),(768,1024),(1024,768),(1440,900))
JS=r"""()=>{const de=document.documentElement,vw=de.clientWidth,res={sw:de.scrollWidth,vw:vw,off:[],clip:[],hdr:[],rawHtml:[]};
const scrollers=n=>{for(let p=n.parentElement;p;p=p.parentElement){const s=getComputedStyle(p);if(/(auto|scroll|hidden)/.test(s.overflowX)&&p!==document.body&&p!==de)return true;if(p.id==='toc'||p.id==='navdrop'||p.classList.contains('lm-view')||p.classList.contains('leaflet-container')||p.classList.contains('schematic')||p.id==='vpop'||p.classList.contains('vpop'))return true}return false};
const vh=innerHeight;
document.querySelectorAll('main *').forEach(n=>{const r=n.getBoundingClientRect();if(!r.width||getComputedStyle(n).position==='fixed')return;
 if(r.bottom<0||r.top>vh)return; // off-screen (content-visibility may cache a stale wider size)
 if((r.right>vw+2||r.left<-2)&&!scrollers(n))res.off.push((n.className||n.tagName)+' '+Math.round(r.left)+'→'+Math.round(r.right));
 const s=getComputedStyle(n);if(['P','LI','TD','B','SPAN','A','H2','H3','H4','SMALL'].includes(n.tagName)&&s.overflowX==='visible'&&n.scrollWidth>n.clientWidth+2&&n.clientWidth>0&&s.display!=='inline'&&!scrollers(n))res.clip.push(n.tagName+'.'+n.className+':'+n.textContent.slice(0,20))});
const hs=[...document.querySelectorAll('.top > *')].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.getBoundingClientRect());
for(let i=0;i<hs.length;i++)for(let j=i+1;j<hs.length;j++){const a=hs[i],b=hs[j];if(a.right>b.left+1&&b.right>a.left+1&&a.bottom>b.top&&b.bottom>a.top)res.hdr.push(i+'x'+j)}
const rawMatches=(document.body.innerText||'').match(/<(?:a\s+href|b\s+class|button|span\s+class|small|div|table|tr|td|th)[\s>]/gi);if(rawMatches)res.rawHtml=rawMatches.slice(0,8);res.off=res.off.slice(0,8);res.clip=res.clip.slice(0,8);return res}"""
CLICK_JS=r"""async () => {
  const log=[];
  const vis=e=>e && getComputedStyle(e).display!=='none';
  document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'));
  // open/close details 3 times
  for(const d of [...document.querySelectorAll('details')].slice(0,12)){
    for(let i=0;i<3;i++){d.open=true; await new Promise(r=>setTimeout(r,30)); d.open=false; await new Promise(r=>setTimeout(r,20)); d.open=true}
    log.push('details');
  }
  for(const f of document.querySelectorAll('.flip')){
    f.classList.add('on'); await new Promise(r=>setTimeout(r,40)); f.classList.remove('on'); await new Promise(r=>setTimeout(r,20)); f.classList.add('on');
    log.push('flip');
  }
  for(const bar of [...document.querySelectorAll('.tlf, .rmodes, .maptools')].slice(0,8)){
    const btns=[...bar.querySelectorAll('button')];
    for(const b of btns){ for(let i=0;i<2;i++){ b.click(); await new Promise(r=>setTimeout(r,40)); } }
    log.push('btns:'+btns.length);
  }
  // video facades + explainers (only first two facades to avoid many network iframes)
  const fac=[...document.querySelectorAll('.vid-play')].slice(0,2);
  for(const b of fac){ b.click(); await new Promise(r=>setTimeout(r,80)); log.push('vid'); }
  for(const b of document.querySelectorAll('.ex-play, .ex-reset')){
    b.click(); await new Promise(r=>setTimeout(r,80)); log.push('ex');
  }
  for(const sel of document.querySelectorAll('.lm-src')){
    const opts=[...sel.options].map(o=>o.value);
    for(const v of opts.slice(0,4)){ sel.value=v; sel.dispatchEvent(new Event('change',{bubbles:true})); await new Promise(r=>setTimeout(r,80)); }
    sel.value='auto'; sel.dispatchEvent(new Event('change',{bubbles:true}));
    log.push('src:'+opts.length);
  }
  return log;
}"""


TOC_JS=r"""async () => {
  const html=document.documentElement, toc=document.getElementById('toc'), log=[];
  if(!toc) return ['no-toc'];
  const wide=innerWidth>1100;
  if(wide) html.classList.remove('toc-off'); else html.classList.add('toc-open');
  const nodes=[...document.querySelectorAll('#toc .toc-n')];
  log.push('nodes:'+nodes.length);
  log.push('l1:'+document.querySelectorAll('#toc .t1').length);
  log.push('l2:'+document.querySelectorAll('#toc .t2').length);
  log.push('l3:'+document.querySelectorAll('#toc .t3').length);
  // expand all, collapse all, expand all
  const withKids=nodes.filter(li=>li.querySelector(':scope > ol'));
  withKids.forEach(li=>li.classList.remove('fold'));
  withKids.forEach(li=>li.classList.add('fold'));
  withKids.forEach(li=>li.classList.remove('fold'));
  const tws=[...document.querySelectorAll('#toc .toc-tw:not(.sp)')];
  for(const b of tws.slice(0,20)){ b.click(); await new Promise(r=>setTimeout(r,2)); b.click(); }
  log.push('twirls:'+tws.length);
  // drawer open/close on narrow
  if(!wide){
    html.classList.add('toc-open'); await new Promise(r=>setTimeout(r,30));
    html.classList.remove('toc-open'); await new Promise(r=>setTimeout(r,20));
    html.classList.add('toc-open'); log.push('drawer');
  }
  return log;
}"""


VERSE_JS=r"""async () => {
  const log=[];
  const html=document.documentElement;
  html.classList.remove('toc-open');
  html.style.scrollBehavior='auto';
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const vrs=[...document.querySelectorAll('main .vr[data-r]')];
  log.push('vr:'+vrs.length);
  if(!vrs.length) return log;

  const book=el=>(el.dataset.r||'').split('.')[0];
  const pick=[];
  const add=el=>{if(el && !pick.includes(el)) pick.push(el)};
  add(vrs[0]);
  const seen=new Set();
  for(const el of vrs){const b=book(el); if(!seen.has(b)){seen.add(b); add(el); if(seen.size>=5) break}}
  add(document.querySelector('main table .vr[data-r]'));
  add(vrs.find(e=>{const r=e.getBoundingClientRect(); return r.right>innerWidth-80 || r.left<40}) || vrs[Math.min(3,vrs.length-1)]);
  add(vrs[Math.floor(vrs.length/3)]);
  add(vrs[Math.floor(vrs.length/2)]);
  add(vrs[Math.floor(vrs.length*2/3)]);
  add(vrs[vrs.length-1]);
  const step=Math.max(1, Math.floor(vrs.length/10));
  for(let i=0;i<vrs.length && pick.length<10;i+=step) add(vrs[i]);

  async function waitPop(wantOpen, wantText){
    const t0=performance.now();
    while(performance.now()-t0<4000){
      const pop=document.getElementById('vpop');
      const vis=!!(pop && !pop.hidden && getComputedStyle(pop).display!=='none');
      const bd=pop && pop.querySelector('.vpbd');
      const txt=(bd&&bd.textContent||'').trim();
      const loading=!!(bd&&bd.querySelector('.vpld'));
      const hasText=txt && !loading;
      if(wantOpen && vis && (!wantText || hasText)) return pop;
      if(!wantOpen && (!pop || pop.hidden)) return true;
      await sleep(25);
    }
    return null;
  }

  let pass=0, fail=0;
  for(const el of pick.slice(0,5)){
    let d=el.closest('details:not([open])');
    while(d){ d.open=true; d=d.parentElement && d.parentElement.closest('details:not([open])'); }
    el.scrollIntoView({block:'center', inline:'nearest', behavior:'instant'});
    await sleep(40);
    el.click();
    const pop=await waitPop(true, true);
    if(pop){
      const kind=pop.classList.contains('sheet')?'sheet':'pop';
      const txt=(pop.querySelector('.vpbd')||{}).textContent||'';
      log.push('open:'+kind);
      if(/无法载入|尚未离线/.test(txt)){ log.push('text:missing'); fail++; }
      else { log.push('text:ok'); pass++; }
    } else { log.push('open:fail'); fail++; }
    el.click();
    const closed=await waitPop(false, false);
    log.push('toggle:'+(closed?'closed':'open'));
    if(closed) pass++; else fail++;
    el.click();
    const pop2=await waitPop(true, true);
    document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape', bubbles:true}));
    const esc=await waitPop(false, false);
    log.push('esc:'+(esc?'closed':'open'));
    if(pop2 && esc) pass++; else fail++;
  }
  log.push('pass:'+pass, 'fail:'+fail);
  return log;
}"""


MMAP_JS=r"""async () => {
  const log=[];
  const html=document.documentElement;
  html.style.scrollBehavior='auto';
  const maps=[...document.querySelectorAll('.imap[data-mmap]')];
  log.push('maps:'+maps.length);
  if(maps.length===0){ log.push('maps:none'); fail++; }
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  let fail=0, pass=0;
  for(const root of maps){
    const id=root.getAttribute('data-mmap')||'?';
    const tabs=[...root.querySelectorAll('.mmap-tab')];
    if(tabs.length!==5){ log.push(id+':tabs:'+tabs.length); fail++; }
    else pass++;
    for(const tab of tabs){
      tab.click();
      await sleep(30);
      const key=tab.getAttribute('data-pane');
      const pane=root.querySelector('.mmap-pane[data-pane="'+key+'"]');
      const vis=pane && !pane.hidden && getComputedStyle(pane).display!=='none';
      if(vis) pass++; else { log.push(id+':pane:'+key+':fail'); fail++; }
    }
    // restore fit & test blind-recall「默记」
    const fitTab=root.querySelector('.mmap-tab[data-pane="fit"]');
    if(fitTab){ fitTab.click(); await sleep(20); }
    const blindBtn=root.querySelector('.mmap-blind');
    if(!blindBtn){ log.push(id+':blind:fail'); fail++; }
    else {
      blindBtn.click(); await sleep(20);
      const isBlind=root.classList.contains('blind');
      const firstTile=root.querySelector('.icm-t');
      if(firstTile){ firstTile.click(); await sleep(15); }
      const revOk=!firstTile || firstTile.classList.contains('rev');
      blindBtn.click(); await sleep(15);
      const offOk=!root.classList.contains('blind');
      if(isBlind && revOk && offOk) pass++; else { log.push(id+':blind:fail'); fail++; }
    }
    if(innerWidth<=400){
      const h=root.getBoundingClientRect().height;
      if(h>720){ log.push(id+':tall:'+Math.round(h)); fail++; }
      else pass++;
    }
  }
  log.push('mpass:'+pass, 'mfail:'+fail);
  return log;
}"""

def launch(p):
    return p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--headless=new","--no-sandbox","--disable-dev-shm-usage"])

async def main():
    so=socket.socket(); so.bind(("127.0.0.1",0)); PORT=so.getsockname()[1]; so.close()
    srv=subprocess.Popen([sys.executable,"-m","http.server",str(PORT),"--bind","127.0.0.1","-d",D],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(0.6)
    rep={}; bad=0
    async with async_playwright() as p:
        b=await launch(p)
        for w,h in WIDTHS:
            ctx=await b.new_context(viewport={"width":w,"height":h},device_scale_factor=1); pg=await ctx.new_page(); errs=[]; http404=[]
            pg.on("pageerror",lambda e:errs.append(str(e)))
            pg.on("console",lambda m:errs.append("console:"+m.text) if m.type=="error" and "127.0.0.1" in (m.location.get("url","") if isinstance(m.location,dict) else "") else None)
            pg.on("response",lambda resp:http404.append(f"{resp.status}:{resp.url}") if resp.status>=400 and "127.0.0.1" in resp.url else None)
            for f in PAGES:
                await pg.goto(f"http://127.0.0.1:{PORT}/{f}",wait_until="domcontentloaded", timeout=60000)
                await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
                await pg.wait_for_timeout(200)
                clicks=await pg.evaluate(CLICK_JS)
                await pg.wait_for_timeout(80)
                toc=await pg.evaluate(TOC_JS)
                await pg.wait_for_timeout(80)
                verse=await pg.evaluate(VERSE_JS)
                mmap=await pg.evaluate(MMAP_JS)
                await pg.wait_for_timeout(80)
                # after TOC expand, check overflow again at current width
                assert "启示录" in await pg.title(), f
                r=await pg.evaluate(JS); r["errs"]=errs[:]; r["http404"]=http404[:]; r["clicks"]=clicks; r["toc"]=toc; r["verse"]=verse; r["mmap"]=mmap; errs.clear(); http404.clear()
                def vfail_item(x):
                    if x in ('open:fail','toggle:open','esc:open','text:missing'): return True
                    if x.startswith('fail:'):
                        try: return int(x.split(':',1)[1])>0
                        except: return True
                    return False
                vfail=any(vfail_item(x) for x in (r.get('verse') or []))
                def mfail_item(x):
                    if ':fail' in x or ':tall:' in x or x=='maps:none': return True
                    if x.startswith('mfail:'):
                        try: return int(x.split(':',1)[1])>0
                        except: return True
                    return False
                mfail=any(mfail_item(x) for x in (r.get('mmap') or []))
                ok = r["sw"]<=r["vw"]+2 and not r["off"] and not r["clip"] and not r["hdr"] and not r["errs"] and not r["http404"] and not r["rawHtml"] and not vfail and not mfail
                # desktop: also check min/max toc widths for overflow
                if w>=1024 and f in ("history.html","index.html","churches.html"):
                    for tw in (200, 560):
                        await pg.evaluate(f"document.documentElement.classList.add('toc-drag');document.documentElement.style.setProperty('--tocw','{tw}px');document.documentElement.classList.remove('toc-off')")
                        await pg.wait_for_timeout(80)
                        r2=await pg.evaluate(JS)
                        r.setdefault("tocw",[]).append({tw:{"sw":r2["sw"],"off":r2["off"][:2],"clip":r2["clip"][:2]}})
                        if r2["off"] or r2["clip"] or r2["sw"]>r2["vw"]+2:
                            ok=False; r["off"]+=r2["off"]; r["clip"]+=r2["clip"]
                bad += (not ok); rep[f"{w}/{f}"]=r
                print(("OK " if ok else "BAD"),w,f,"sw",r["sw"],"vw",r["vw"],"off",len(r["off"]),"clip",len(r["clip"]),"hdr",len(r["hdr"]),"raw",len(r["rawHtml"]),"404",len(r["http404"]),"err",len(r["errs"]), "v:" + ("FAIL" if vfail else "OK"), "m:" + ("FAIL" if mfail else "OK"))
                if w in (390,768,1440):
                    await pg.screenshot(path=os.path.join(OUT,f"{w}-{f[:-5]}.png"),full_page=False)
                # featured shots
                if w==1440 and f=="history.html":
                    await pg.evaluate("""()=>{const h=document.documentElement;h.classList.remove('toc-off');h.style.setProperty('--tocw','520px');
                      document.querySelectorAll('#toc .toc-n.fold').forEach(li=>li.classList.remove('fold'));
                      document.querySelectorAll('#toc .is-here .toc-tw:not(.sp)').forEach(b=>b.setAttribute('aria-expanded','true'));}""")
                    await pg.wait_for_timeout(200)
                    await pg.screenshot(path=os.path.join(OUT,"v4-desktop-toc-wide.png"),full_page=False)
                if w==390 and f=="history.html":
                    await pg.evaluate("""()=>{document.documentElement.classList.add('toc-open');
                      document.querySelectorAll('#toc .is-here .toc-n.fold').forEach(li=>li.classList.remove('fold'));}""")
                    await pg.wait_for_timeout(200)
                    await pg.screenshot(path=os.path.join(OUT,"v4-mobile-toc-drawer.png"),full_page=False)
                if w==1024 and f=="index.html":
                    await pg.evaluate("""()=>{document.documentElement.classList.remove('toc-off');document.documentElement.classList.add('toc-open');
                      document.documentElement.style.setProperty('--tocw','360px');
                      document.querySelectorAll('#toc .toc-n.fold').forEach(li=>li.classList.remove('fold'));}""")
                    await pg.wait_for_timeout(200)
                    await pg.screenshot(path=os.path.join(OUT,"v4-tablet-toc.png"),full_page=False)
                if w==1440 and f=="bible.html":
                    await pg.evaluate("""()=>{document.documentElement.classList.remove('toc-off');document.documentElement.style.scrollBehavior='auto';}""")
                    el=pg.locator('main .vr[data-r]').first
                    await el.scroll_into_view_if_needed()
                    await el.click()
                    await pg.wait_for_function("()=>{const p=document.getElementById('vpop');const bd=p&&p.querySelector('.vpbd');return p&&!p.hidden&&bd&&bd.textContent.trim()&&!bd.querySelector('.vpld')}", timeout=5000)
                    await pg.screenshot(path=os.path.join(OUT,"v5-desktop-verse-popover.png"),full_page=False)
                    await pg.keyboard.press("Escape")
                if w==390 and f=="bible.html":
                    await pg.evaluate("""()=>{document.documentElement.classList.remove('toc-open');document.documentElement.style.scrollBehavior='auto';}""")
                    el=pg.locator('main .vr[data-r]').first
                    await el.scroll_into_view_if_needed()
                    await el.click()
                    await pg.wait_for_function("()=>{const p=document.getElementById('vpop');const bd=p&&p.querySelector('.vpbd');return p&&!p.hidden&&bd&&bd.textContent.trim()&&!bd.querySelector('.vpld')}", timeout=5000)
                    await pg.screenshot(path=os.path.join(OUT,"v5-mobile-verse-sheet.png"),full_page=False)
                    await pg.keyboard.press("Escape")
                if w==390 and f=="forms.html":
                    await pg.evaluate("""()=>{document.documentElement.classList.remove('toc-open');document.documentElement.style.scrollBehavior='auto';}""")
                    loc=pg.locator('.imap[data-mmap="hc"]')
                    await loc.scroll_into_view_if_needed()
                    await pg.wait_for_timeout(200)
                    await loc.screenshot(path=os.path.join(OUT,"v6-mobile-mmap-hc.png"))
                if w==390 and f=="churches.html":
                    await pg.evaluate("""()=>{document.documentElement.classList.remove('toc-open');document.documentElement.style.scrollBehavior='auto';}""")
                    loc=pg.locator('.imap[data-mmap="ch7"]')
                    await loc.scroll_into_view_if_needed()
                    await pg.wait_for_timeout(200)
                    await loc.screenshot(path=os.path.join(OUT,"v6-mobile-mmap-churches.png"))
                if w==390 and f=="index.html":
                    await pg.evaluate("""()=>{document.documentElement.classList.remove('toc-open');document.documentElement.style.scrollBehavior='auto';}""")
                    loc=pg.locator('.imap[data-mmap="ch22"]')
                    await loc.scroll_into_view_if_needed()
                    await pg.wait_for_timeout(200)
                    await loc.screenshot(path=os.path.join(OUT,"v6-mobile-mmap-ch22.png"))
            await ctx.close()
        # v7 dedicated functional tests & 5 featured screenshots
        ctx1440 = await b.new_context(viewport={"width":1440,"height":900}, device_scale_factor=1)
        p14 = await ctx1440.new_page()
        await p14.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="domcontentloaded")
        await p14.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
        await p14.click("#searchbtn")
        await p14.fill("#sq", "无千禧年")
        await p14.wait_for_function("document.querySelectorAll('#sres .s-it').length >= 3", timeout=5000)
        scnt = await p14.locator("#sres .s-it").count()
        print("V7 SEARCH TEST:", scnt, "results for 无千禧年")
        await p14.screenshot(path="/workspace/v7-desktop-1440-nav-search.png", full_page=False)
        await ctx1440.close()

        ctx1280 = await b.new_context(viewport={"width":1280,"height":800}, device_scale_factor=1)
        p12 = await ctx1280.new_page()
        await p12.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="domcontentloaded")
        await p12.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
        await p12.click("#morebtn")
        await p12.wait_for_timeout(150)
        nav_ov = await p12.evaluate("document.querySelector('.mainnav').scrollWidth > document.querySelector('.mainnav').clientWidth + 2")
        print("V7 1280 NAV OVERFLOW:", nav_ov)
        await p12.screenshot(path="/workspace/v7-desktop-1280-nav.png", full_page=False)
        await ctx1280.close()

        ctx390 = await b.new_context(viewport={"width":390,"height":844}, device_scale_factor=2)
        p39 = await ctx390.new_page()
        # 1) Phone index hero + SVG mind map
        await p39.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="domcontentloaded")
        await p39.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
        await p39.locator("#mindmap").scroll_into_view_if_needed()
        await p39.wait_for_timeout(200)
        await p39.screenshot(path="/workspace/v7-phone-index-mindmap.png", full_page=False)

        # 2) Phone fixed memory.html table (stacked card rows, 0 raw HTML)
        await p39.goto(f"http://127.0.0.1:{PORT}/memory.html", wait_until="domcontentloaded")
        await p39.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
        await p39.locator("#m2").scroll_into_view_if_needed()
        await p39.wait_for_timeout(200)
        await p39.screenshot(path="/workspace/v7-phone-memory-table.png", full_page=False)

        # 3) Forms.html HC/BC/Dort anchor jumps + fixed keyword spectrum + recitation
        await p39.goto(f"http://127.0.0.1:{PORT}/forms.html", wait_until="domcontentloaded")
        await p39.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
        # Test tile click -> auto-opens #hc-ld15
        await p39.click('.imap[data-mmap="hc"] a[href="#hc-ld15"]')
        await p39.wait_for_timeout(250)
        hc_open = await p39.evaluate("document.getElementById('hc-full').open && document.getElementById('hc-ld15').open")
        await p39.click('.imap[data-mmap="bc"] a[href="#bc-art29"]')
        await p39.wait_for_timeout(250)
        bc_open = await p39.evaluate("document.getElementById('bc-full').open && document.getElementById('bc-art29').open")
        print("V7 FORMS ANCHOR JUMP TEST: hc-ld15:", hc_open, "bc-art29:", bc_open)
        await p39.locator("#hc-ld15").scroll_into_view_if_needed()
        await p39.wait_for_timeout(200)
        await p39.screenshot(path="/workspace/v7-forms-hc-full-kw.png", full_page=False)
        await ctx390.close()
        await b.close()
    srv.terminate(); json.dump(rep,open(os.path.join(OUT,"qa.json"),"w"),ensure_ascii=False,indent=1); print("BAD PAGES",bad)
asyncio.run(main())
