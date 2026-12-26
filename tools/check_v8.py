# -*- coding: utf-8 -*-
import asyncio, json, os, re, glob, subprocess, time, socket
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs")

# 1. Summarize build/qa/qa.json
qa = json.load(open(os.path.join(ROOT, "build", "qa", "qa.json"), encoding="utf-8"))
rows = qa if isinstance(qa, list) else list(qa.values())
bad_ov, bad_hdr, bad_raw, bad_err, bad_vr, bad_mm = [], [], [], [], [], []
vr_pass = 0
for r in rows:
    k = f"{r.get('page', r.get('p'))}@{r.get('w', r.get('width'))}"
    if (r.get("sw", 0) > r.get("vw", 0) + 2) or r.get("off"):
        bad_ov.append((k, r.get("sw"), r.get("vw"), r.get("off")))
    if r.get("hdr"):
        bad_hdr.append((k, r.get("hdr")))
    if r.get("rawHtml"):
        bad_raw.append((k, r.get("rawHtml")))
    if r.get("errs"):
        bad_err.append((k, r.get("errs")))
    for x in r.get("verse") or []:
        if x.startswith("pass:"):
            vr_pass += int(x.split(":")[1])
        if "fail" in x and not x.endswith("fail:0"):
            bad_vr.append((k, x))
    for x in r.get("mmap") or []:
        if "fail" in x and not x.endswith("fail:0"):
            bad_mm.append((k, x))

print(f"QA combos: {len(rows)} | vr_pass: {vr_pass}")
print("Overflow:", len(bad_ov), bad_ov[:5])
print("Header overlap:", len(bad_hdr), bad_hdr[:5])
print("Raw HTML:", len(bad_raw), bad_raw[:5])
print("Console/404 errs:", len(bad_err), bad_err[:5])
print("Verse fails:", len(bad_vr), bad_vr[:5])
print("Mmap fails:", len(bad_mm), bad_mm[:5])

# 2. Check all internal links & anchors
files = {os.path.basename(p): open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(D, "*.html"))}
ids = {fn: set(re.findall(r'\bid="([^"]+)"', html)) for fn, html in files.items()}
dead = []
for fn, html in files.items():
    for href in re.findall(r'href="([^"]+)"', html):
        if href.startswith(("http", "mailto:", "javascript:", "data:", "assets/")):
            continue
        if href.startswith("#"):
            if href[1:] and href[1:] not in ids[fn]:
                dead.append((fn, href))
        else:
            p, _, anc = href.partition("#")
            if p not in files:
                dead.append((fn, href))
            elif anc and anc not in ids[p]:
                dead.append((fn, href))
print("HTML files:", len(files), "| Dead links/anchors:", len(dead))
for d in dead[:15]:
    print("  DEAD:", d)

# 3. Capture 5 clean v8 screenshots (desktop dark, desktop light, phone, topics visual, verse popup) + light-theme overflow check
async def shots():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    srv = subprocess.Popen(["python3", "-m", "http.server", str(port), "--directory", D],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    base = f"http://127.0.0.1:{port}"
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch()
            # Shot 1: Desktop 1440 dark — new index.html with grouped nav + reference-style TOC + dropdown open
            pg = await br.new_page(viewport={"width": 1440, "height": 900})
            await pg.goto(f"{base}/index.html", wait_until="networkidle")
            await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
            await pg.click(".mainnav .ng:nth-child(4) .ngb")
            await pg.wait_for_timeout(180)
            await pg.screenshot(path="/workspace/v8-desktop-home-toc.png")

            # Shot 2: Desktop 1440 LIGHT theme — contrast verification on index.html (memory map + cards)
            await pg.click(".mainnav .ng:nth-child(4) .ngb")
            await pg.click("#themebtn")
            await pg.wait_for_timeout(200)
            await pg.evaluate("window.scrollTo(0, 320)")
            await pg.wait_for_timeout(150)
            await pg.screenshot(path="/workspace/v8-desktop-light-contrast.png")

            # Shot 3: Desktop 1440 — new topics.html (worship SVG + memory map) in light theme
            await pg.goto(f"{base}/topics.html", wait_until="networkidle")
            await pg.evaluate("document.documentElement.dataset.theme='light'; document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
            await pg.wait_for_timeout(200)
            await pg.evaluate("window.scrollTo(0, 560)")
            await pg.wait_for_timeout(150)
            await pg.screenshot(path="/workspace/v8-topics-light-svg.png")

            # Shot 4: Desktop 1440 — RCUV verse popup on topics.html (dark theme)
            await pg.evaluate("document.documentElement.dataset.theme='night'")
            vr = pg.locator("main p .vr[data-r]").first
            await vr.scroll_into_view_if_needed()
            await vr.click()
            await pg.wait_for_timeout(350)
            await pg.screenshot(path="/workspace/v8-verse-popup.png")
            await pg.close()

            # Shot 5: Phone 390 — new index.html mobile view + TOC drawer
            pg2 = await br.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            await pg2.goto(f"{base}/index.html", wait_until="networkidle")
            await pg2.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
            await pg2.wait_for_timeout(180)
            await pg2.screenshot(path="/workspace/v8-phone-home.png")
            await pg2.close()

            await br.close()
        print("Saved 5 screenshots under /workspace/v8-*.png")
    finally:
        srv.terminate()

asyncio.run(shots())
