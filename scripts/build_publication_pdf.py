"""Render the approved public BM-E001 page into its release PDF; no network access."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"assets/publications/BM-E001.pdf"
OUT.parent.mkdir(parents=True,exist_ok=True)
css="@page {size:A4; margin:19mm 20mm;} html{color-scheme:light}body{background:#fff;color:#20242a;font-family:Lato,Arial,sans-serif;font-size:10.5pt;line-height:1.4;print-color-adjust:exact;-webkit-print-color-adjust:exact}.shell{max-width:none;padding:0}.top,.actions,.toc,.foot,.skip{display:none}.hero{padding:5mm 0 7mm;border-bottom:2px solid #922f2b;margin-bottom:5mm;max-width:none!important}.hero h1{font-size:28pt;line-height:1.08;letter-spacing:-.03em;margin:4mm 0 5mm}.kicker{font-family:Lato,Arial,sans-serif;font-size:9pt;color:#922f2b}.deck{font-size:14pt;line-height:1.4;color:#505865}.byline{font-size:11pt;margin:5mm 0 0}.byline span{font-size:10pt;color:#505865}.article-layout{display:block!important;padding:0}.article-layout article{width:100%}article h2{font-size:18pt;line-height:1.2;color:#922f2b;margin:6mm 0 3mm;break-after:avoid}article h3{font-size:13pt;margin:4mm 0 2mm;break-after:avoid}article p{margin:0 0 2.7mm;orphans:3;widows:3}article li{margin-bottom:1mm}article table{font-size:9.5pt;line-height:1.35;margin:4mm 0 5mm;break-inside:avoid}article th,article td{border-color:#d5d7dc;padding:2.4mm 3mm}article th{background:#f1e9e6;color:#762722}figure{background:#f5f6f7;border:1px solid #d4d7db;padding:3mm;margin:4mm 0;break-inside:avoid}.figure-image{max-width:90mm}figcaption{font-size:9pt;color:#48515b;line-height:1.4;margin:3mm 0 0}figcaption strong{color:#252930}a{color:#922f2b}html,body{width:auto!important;min-width:0!important}:root{color-scheme:light!important;background:#fff!important}"
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    context=browser.new_context(viewport={"width":1000,"height":1200},reduced_motion="reduce")
    context.route("**/*",lambda route: route.continue_() if route.request.url.startswith("data:") or route.request.url.startswith("file:") else route.abort())
    page=context.new_page()
    page.goto((ROOT/"bm-e001.html").as_uri(),wait_until="load")
    assert page.locator("figure img").count()==3
    assert page.evaluate("async () => { await Promise.all([...document.images].map(i=>i.decode())); return [...document.images].every(i=>i.naturalWidth>0) }")
    page.emulate_media(media="print")
    page.add_style_tag(content=css)
    page.pdf(path=str(OUT),format="A4",print_background=True,prefer_css_page_size=True,display_header_footer=True,header_template='<div style="box-sizing:border-box;width:100%;margin:0 20mm;font:8px Arial;color:#922f2b;display:flex;justify-content:space-between"><span>BM-E001 / INDEPENDENT ENGINEERING</span><span style="color:#616775">VERSION 3.0</span></div>',footer_template='<div style="box-sizing:border-box;width:100%;margin:0 20mm;font:9px Arial;color:#616775;display:flex;justify-content:space-between"><span>Bhavesh Manhar / 0xTonyb</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>',margin={"top":"19mm","bottom":"19mm","left":"20mm","right":"20mm"},tagged=True,outline=True)
    browser.close()
reader=PdfReader(str(OUT))
text=" ".join(p.extract_text() or "" for p in reader.pages)
for required in ["BlackMagic: Engineering for Human Accountability","A conceptual model of responsibility","Three kinds of evidence","Project and Disclosure Statement","Bhavesh Manhar"]:
    assert required in " ".join(text.split()),required
assert "OWNER REVIEW" not in text and "Approval preview" not in text
assert 7 <= len(reader.pages) <= 15
print("PUBLICATION_PDF:",len(reader.pages),"pages",OUT.stat().st_size,"bytes",hashlib.sha256(OUT.read_bytes()).hexdigest())
