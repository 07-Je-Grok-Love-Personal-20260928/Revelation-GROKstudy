# TOC/scroll-only throttled perf (no verse clicks). Usage:
#   python3 tools/perf_scroll.py DOCS_DIR OUT.json [page.html ...]
import json, time, subprocess, socket, sys, os
from playwright.sync_api import sync_playwright

D = sys.argv[1] if len(sys.argv)>1 else '/workspace/Revelation-GROKstudy/docs'
OUT = sys.argv[2] if len(sys.argv)>2 else '/workspace/Revelation-GROKstudy/build/perf_scroll.json'
PAGES = sys.argv[3:] or ['history.html', 'bible.html']

so=socket.socket(); so.bind(('127.0.0.1',0)); PORT=so.getsockname()[1]; so.close()
srv=subprocess.Popen([sys.executable,'-m','http.server',str(PORT),'--bind','127.0.0.1','-d',D],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(0.4)

def measure(page, path, label):
    page.goto('about:blank')
    t0=time.perf_counter()
    page.goto(f'http://127.0.0.1:{PORT}/{path}', wait_until='domcontentloaded', timeout=60000)
    page.wait_for_timeout(300)
    nav=page.evaluate('''() => {
      const n=performance.getEntriesByType('navigation')[0]||{};
      const paints=Object.fromEntries(performance.getEntriesByType('paint').map(x=>[x.name,x.startTime]));
      return {dcl:n.domContentLoadedEventEnd, load:n.loadEventEnd, fp:paints['first-paint'], fcp:paints['first-contentful-paint'],
              nodes:document.getElementsByTagName('*').length, blur:[...document.querySelectorAll('*')].filter(e=>{const f=getComputedStyle(e).backdropFilter||getComputedStyle(e).webkitBackdropFilter;return f&&f!=='none'}).length};
    }''')
    scroll=page.evaluate('''async () => {
      const longs=[];
      try{
        const po=new PerformanceObserver((list)=>{for(const e of list.getEntries())longs.push({d:+e.duration.toFixed(1),s:+e.startTime.toFixed(1)})});
        po.observe({type:'longtask',buffered:true});
      }catch(e){}
      const start=performance.now(); let frames=0, last=start, gaps=0;
      const t0=start;
      await new Promise(res=>{
        function tick(t){
          frames++; if(t-last>20) gaps++; last=t;
          if(t-t0<2500){ window.scrollBy(0, 40); requestAnimationFrame(tick); }
          else res();
        }
        requestAnimationFrame(tick);
      });
      const el=performance.now()-start;
      // Snapshot scroll-only long tasks BEFORE any click (clicks must not contaminate TBT)
      const fromObs=longs.slice();
      const tbt=fromObs.reduce((s,e)=>s+Math.max(0,(e.d||0)-50),0);
      const scrollStats={ms:+el.toFixed(1), frames, fps:+(frames*1000/el).toFixed(1), longGaps20ms:gaps,
              longTasks:fromObs.length, longTaskMs:+fromObs.reduce((s,e)=>s+(e.d||0),0).toFixed(1),
              tbt:+tbt.toFixed(1), scrollH:document.documentElement.scrollHeight};
      // INP-ish: TOC button only — never click a verse ref; excluded from TBT
      const b=document.getElementById('tocbtn');
      const i0=performance.now();
      if(b){ b.click(); await new Promise(r=>setTimeout(r,40)); b.click(); }
      scrollStats.inp_click_ms=+(performance.now()-i0).toFixed(1);
      return scrollStats;
    }''')
    return {'label':label, 'page':path, 'wall':round(time.perf_counter()-t0,3),
            **{k:(round(v,2) if isinstance(v,float) else v) for k,v in {**nav,**scroll}.items()}}

out={}
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--headless=new','--no-sandbox','--disable-dev-shm-usage'])
    for name,w,h in [('desktop',1440,900),('mobile',390,844)]:
        ctx=browser.new_context(viewport={'width':w,'height':h}, device_scale_factor=1)
        page=ctx.new_page()
        cdp=ctx.new_cdp_session(page)
        cdp.send('Emulation.setCPUThrottlingRate', {'rate':4})
        out[name]={}
        # warmup so first-page chrome/JIT cost is not billed to v4 or v5
        page.goto(f'http://127.0.0.1:{PORT}/{PAGES[0]}', wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(400)
        page.goto('about:blank')
        for path in PAGES:
            rec=measure(page, path, name)
            out[name][path]=rec
            print(name, path, json.dumps(rec, ensure_ascii=False))
        ctx.close()
    browser.close()
srv.terminate()
os.makedirs(os.path.dirname(os.path.abspath(OUT)) or '.', exist_ok=True)
json.dump(out, open(OUT,'w'), indent=2, ensure_ascii=False)
print('wrote', OUT)
