"""Release audit: real Chromium, synthetic demo only; no target operations."""
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "release-evidence"
OUT.mkdir(exist_ok=True)
BASE = "http://127.0.0.1:8765"
pages = sorted(p.name for p in ROOT.glob("*.html"))
results = {"pages": [], "demo_stages": [], "interactions": [], "accessibility": [], "failures": []}
axe_path = Path(os.environ["AXE_JS"])
axe = axe_path.read_text(encoding="utf-8")
def gate(ok, message):
    if not ok:
        results["failures"].append(message)
    return ok
def test(name, fn):
    try:
        fn()
        results["interactions"].append({"name":name,"pass":True})
    except Exception as exc:
        results["interactions"].append({"name":name,"pass":False,"error":str(exc)})
        gate(False, name+": "+str(exc))
def measure(page):
    return page.evaluate("""() => ({
        width:document.documentElement.scrollWidth, viewport:innerWidth,
        brokenImages:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.getAttribute('src')),
        visibleOutside:[...document.querySelectorAll('main a,main button,main select,header a,header button')].filter(e=>{
          const r=e.getBoundingClientRect(); const s=getComputedStyle(e);
          return r.width>0&&r.height>0&&s.visibility!=='hidden'&&
          (r.right>innerWidth+1||r.left < -1)&&!e.closest('.skip-link, .mobile-nav:not(.is-open)');
        }).map(e=>e.textContent.trim().slice(0,80)),
        navMs:Math.round(performance.getEntriesByType('navigation')[0]?.duration||0),
        transferBytes:performance.getEntriesByType('resource').reduce((n,r)=>n+r.transferSize,0)
    })""")
def check_layout(m,label):
    gate(m["width"]<=m["viewport"]+1,label+": page overflow")
    gate(not m["brokenImages"],label+": broken images "+str(m["brokenImages"]))
    gate(not m["visibleOutside"],label+": controls outside viewport "+str(m["visibleOutside"]))
def run_axe(page, label):
    # DevTools evaluation injects only the local axe engine; production CSP remains active.
    page.evaluate("""async () => { await document.fonts.ready; await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))); delete window.axe; }""")
    page.evaluate(axe)
    report=page.evaluate("""async () => {
      const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
      return {violations:r.violations.map(v=>({id:v.id,impact:v.impact,help:v.help,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),incomplete:r.incomplete.map(v=>({id:v.id,nodes:v.nodes.length}))};
    }""")
    results["accessibility"].append({"page":label,**report})
    for v in report["violations"]:
        print("A11Y_FINDING:"+json.dumps({"page":label,**v}),flush=True)
    gate(not any(v["impact"] in ("critical","serious") for v in report["violations"]),label+": serious/critical accessibility violation")
def pick(page,i):
    if page.locator("#stageSelect").is_visible():
        page.locator("#stageSelect").select_option(str(i))
    else:
        page.locator(f'.stage-button[data-index="{i}"]').click()
    assert page.locator("#stageCounter").inner_text()==f"{i+1} of 9"
    assert page.locator("#stageSelect").input_value()==str(i)
def demo_tests(page, device):
    def interaction():
        for i in range(9):
            pick(page,i)
            m=measure(page)
            results["demo_stages"].append({"device":device,"stage":i+1,**m})
            check_layout(m,device+" demo stage "+str(i+1))
            if device in ("mobile","desktop"):
                run_axe(page,device+" light demo stage "+str(i+1))
                page.locator("#themeToggle").click()
                run_axe(page,device+" dark demo stage "+str(i+1))
                page.locator("#themeToggle").click()
        pick(page,1)
        page.locator('[data-action="deny"]').click()
        assert "denied" in page.locator(".approval-card").inner_text().lower()
        page.locator('[data-action="approve"]').click()
        assert "Approval recorded" in page.locator(".approval-card").inner_text()
        page.locator('[data-action="withdraw"]').click()
        assert "Awaiting operator decision" in page.locator(".approval-card").inner_text()
        pick(page,3)
        assert page.locator("details.observation").count()==6
        page.locator('[data-filter="authorization"]').click()
        assert 0<page.locator("details.observation").count()<6
        page.locator('[data-filter="all"]').click()
        page.locator("details.observation summary").first.click()
        assert page.locator("details.observation").first.get_attribute("open") is not None
        pick(page,5)
        page.locator('[data-conflict="FND-002"]').click()
        assert "Cross-account order returned" in page.locator("#conflictPanel").inner_text()
        page.locator('[data-conflict="FND-001"]').click()
        assert "Server rejects the action" in page.locator("#conflictPanel").inner_text()
        pick(page,8)
        assert "SIMULATION" in page.locator(".report-watermark").inner_text()
        page.locator("#themeToggle").click()
        theme=page.locator("html").get_attribute("data-theme")
        page.locator("#themeToggle").click()
        assert theme!=page.locator("html").get_attribute("data-theme")
        page.locator("#nextBtn").click()
        assert page.locator("#stageCounter").inner_text()=="1 of 9"
        assert page.locator("#prevBtn").is_disabled()
        page.locator("#nextBtn").click()
        assert page.locator("#stageCounter").inner_text()=="2 of 9"
        page.locator("#prevBtn").click()
        assert page.locator("#stageCounter").inner_text()=="1 of 9"
        pick(page,4)
        page.locator("#resetDemo").click()
        assert page.locator("#stageCounter").inner_text()=="1 of 9"
        pick(page,5)
        page.reload(wait_until="networkidle")
        assert page.locator("#stageCounter").inner_text()=="1 of 9"
    test(device+" nine stages, approval, filter, conflict, theme, reset and reload",interaction)
def homepage_tests(page,device):
    def interaction():
        if page.locator(".menu-button").is_visible():
            page.locator(".menu-button").click()
            assert page.locator(".menu-button").get_attribute("aria-expanded")=="true"
            page.keyboard.press("Escape")
            assert page.locator(".menu-button").get_attribute("aria-expanded")=="false"
        page.locator(".v3-filters button",has_text="Cloud").click()
        assert page.locator(".credential-list [data-topic]:visible").count()==1
        page.locator(".v3-filters button",has_text="All credentials").click()
        assert page.locator(".credential-list [data-topic]:visible").count()==8
        page.locator("#tab-ai").click()
        assert page.locator("#tab-ai").get_attribute("aria-selected")=="true"
        page.locator("#tab-ai").press("ArrowLeft")
        assert page.locator("#tab-operations").get_attribute("aria-selected")=="true"
        page.locator('[data-method-step="validate"]').click()
        assert page.locator('[data-method-step="validate"]').get_attribute("aria-pressed")=="true"
        assert page.locator("#blackmagic a[href='./bm-e001.html']").is_visible()
        assert page.locator("#blackmagic a[href='./blackmagic-operator-demo.html']").is_visible()
        assert page.locator("#blackmagic a[href='./blackmagic-lab.html']").count()==0
        assert page.locator("#blackmagic figure figcaption").count()==1
        assert not page.locator("#blackmagic .arch-orchestration").count()
        page.locator("#console-launch").click()
        assert page.locator("#terminal-overlay").is_visible()
        page.locator("#terminal-input").fill("help")
        page.locator("#terminal-input").press("Enter")
        assert "whoami" in page.locator("#terminal-output").inner_text()
        page.keyboard.press("Escape")
        assert not page.locator("#terminal-overlay").is_visible()
    test(device+" homepage menu, tabs, methodology, publication and console",interaction)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for device,width,height in [("narrow",320,740),("mobile",390,844),("tablet",768,1024),("desktop",1440,900)]:
        context=browser.new_context(viewport={"width":width,"height":height},reduced_motion="reduce",color_scheme="light")
        page=context.new_page()
        errors=[]; network=[]; csp=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("request",lambda r:network.append(r.url) if not r.url.startswith(BASE+"/") and not r.url.startswith("data:") else None)
        page.on("console",lambda m:csp.append(m.text) if m.type=="error" and ("Content Security Policy" in m.text or "Refused" in m.text) else None)
        # Prevent accidental external traffic while testing. Log any attempt as failure.
        context.route("**/*",lambda route:route.continue_() if route.request.url.startswith(BASE+"/") or route.request.url.startswith("data:") else route.abort())
        for name in pages:
            errors.clear(); network.clear(); csp.clear()
            response=page.goto(BASE+"/"+name,wait_until="networkidle")
            page.evaluate("() => document.images && [...document.images].forEach(i=>i.loading='eager')")
            page.evaluate("async () => await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
            label=device+" "+name
            m=measure(page)
            check_layout(m,label)
            gate(response.status==200,label+": HTTP "+str(response.status))
            gate(not errors,label+": JS errors "+str(errors))
            gate(not network,label+": external requests "+str(network))
            gate(not csp,label+": CSP errors "+str(csp))
            results["pages"].append({"device":device,"page":name,"status":response.status,**m,"errors":errors.copy(),"external":network.copy(),"csp":csp.copy()})
            if device in ("desktop","mobile"):
                run_axe(page,label)
            if name=="blackmagic-operator-demo.html":
                demo_tests(page,device)
                page.screenshot(path=str(OUT/f"{device}-demo.png"),full_page=True)
            if name=="ai-security.html":
                fixture = json.loads((ROOT / "assets/approval-scenarios.json").read_text())
                for i,item in enumerate(fixture["scenarios"]):
                    page.locator("#request").select_option(index=i)
                    assert page.locator("#decision").inner_text() == item["decision"]+" — "+item["reason"]
            if name=="research.html":
                page.locator(".v3-filters button",has_text="Desktop AI").click()
                assert page.locator(".journal-entry:visible").count()==1
                page.locator(".v3-filters button",has_text="All work").click()
                assert page.locator(".journal-entry:visible").count()==3
            if name=="index.html":
                homepage_tests(page,device)
            if name=="bm-e001.html":
                assert page.locator("figure img").count()==3
                assert page.locator("figcaption").count()==3
                assert page.locator("a[download]").count()==1
                with page.expect_download() as download:
                    page.locator("a[download]").click()
                assert Path(download.value.path()).read_bytes().startswith(b"%PDF-")
                assert download.value.suggested_filename=="BM-E001.pdf"
            gate(not errors,label+": interaction JS errors "+str(errors))
            gate(not network,label+": interaction network attempts "+str(network))
            gate(not csp,label+": interaction CSP errors "+str(csp))
        context.close()
    browser.close()
(OUT/"release-audit.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
print("RELEASE_SUMMARY:"+json.dumps({"page_checks":len(results["pages"]),"demo_stage_checks":len(results["demo_stages"]),"interactions":results["interactions"],"a11y": [{"page":v["page"],"violations":[{"id":x["id"],"impact":x["impact"],"nodes":len(x["nodes"])} for x in v["violations"]]} for v in results["accessibility"] if v["violations"]],"failures":results["failures"]}),flush=True)
assert not results["failures"],"Release acceptance has findings; inspect release-audit.json"
