"""Review only. Screenshots are taken from a locally served build, never deployed."""
import hashlib, json, os, subprocess, threading, functools
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

BASE = "9154d04f24d04586a8ce75b5aa30dc2b1ed285fd"
ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUT = ROOT / ".review" / "preview"
OUT.mkdir(parents=True, exist_ok=True)
CSS = DIST / "assets/site.css"
SOURCE = ROOT / "src/assets/site.css"
old = subprocess.check_output(["git", "show", BASE + ":src/assets/site.css"], cwd=ROOT)
new = SOURCE.read_bytes()
srcdiff = subprocess.check_output(["git", "diff", "--name-only", BASE, "HEAD", "--", "src"], cwd=ROOT, text=True).splitlines()
assert srcdiff == ["src/assets/site.css"], srcdiff
assert new.startswith(old), "CSS prefix changed"
assert CSS.read_bytes() == new, "Build did not copy review styling"

def manifest():
    return {str(p.relative_to(DIST)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in DIST.rglob("*") if p.is_file()}

after = manifest()
CSS.write_bytes(old)
before = manifest()
changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
assert changed == ["assets/site.css"], changed
html_files = [k for k in before if k.endswith(".html")]
counts = {ext: sum(k.endswith(ext) for k in before) for ext in (".html",".xml",".txt",".js",".webp",".jpg")}
audit = {"baseline": BASE, "source_changes": srcdiff, "original_css_prefix_identical": True,
         "built_files": len(before), "generated_html": len(html_files),
         "changed_artifacts": changed, "file_counts": counts, "screenshots": [], "browser_tests": [], "warnings": []}

# The same offline build is used for both skins: the source-level and manifest checks
# establish that HTML, meta, JSON-LD, text, links, images, tracking and XML are unchanged.
paths = {"home": "index.html", "services":"services/index.html", "items":"items/index.html",
         "cases":"cases/index.html", "price":"price.html", "estimate":"estimate.html",
         "areas":"areas/index.html", "guide":"guide/index.html", "columns":"column/index.html",
         "reviews":"reviews.html", "faq":"faq.html", "about":"about.html", "contact":"contact.html",
         "videos":"videos.html", "mattress":"items/mattress.html", "office":"services/office.html"}
paths = {n:p for n,p in paths.items() if (DIST/p).is_file()}
for key, pattern in [("region-detail","local/*.html"), ("case-detail","cases/*.html")]:
    options = sorted(p for p in DIST.glob(pattern) if p.name != "index.html")
    if options: paths[key] = str(options[0].relative_to(DIST))

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(DIST)))
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = "http://127.0.0.1:" + str(server.server_port)
# Do not send production analytics, contact requests or external navigation.
def route_handler(route):
    if route.request.url.startswith(origin + "/"): route.continue_()
    else: route.abort()

def metrics(page):
    return page.evaluate("""() => {
      const root = document.documentElement;
      const shown = el => { const s = getComputedStyle(el); return !!el.getClientRects().length && s.visibility !== 'hidden' && s.display !== 'none'; };
      const visible = [...document.querySelectorAll('main h1, main h2, main h3, main p, main a, main li')].map(shown);
      return {width:root.clientWidth, scroll_width:root.scrollWidth,
      visible, anchor_count:document.querySelectorAll('a[href]').length,
      h1: [...document.querySelectorAll('main h1')].map(x=>x.textContent),
      calls:[...document.querySelectorAll('a[href^="tel:"]')].filter(shown).length,
      kakao:[...document.querySelectorAll('a[href*="pf.kakao.com"]')].filter(shown).length};
    }""")

def click_test(page, selector, expected):
    button = page.locator(selector).filter(visible=True).first
    if not button.count(): return {"expected":expected,"result":"not available"}
    # Disable real navigation only in test, without stopping the existing listener.
    page.evaluate("""() => {
      window.__reviewEvents = [];
      window.gtag = (...a) => window.__reviewEvents.push(a);
      document.addEventListener('click', e => {if(e.target.closest('a[href]')) e.preventDefault();}, {capture:true, once:true});
    }""")
    button.click(timeout=5000)
    events = page.evaluate("window.__reviewEvents.map(a=>a[1])")
    return {"expected":expected,"events":events,"result":"pass" if all(x in events for x in expected) else "fail"}

sizes = {"pc":{"width":1440,"height":1000},"mobile":{"width":390,"height":844}}
observations = {}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for version,skin in [("before",old),("after",new)]:
        CSS.write_bytes(skin)
        for device, view in sizes.items():
            ctx = browser.new_context(viewport=view, device_scale_factor=1, color_scheme="light",
                                      reduced_motion="reduce", is_mobile=(device=="mobile"), has_touch=(device=="mobile"))
            ctx.route("**/*", route_handler)
            ctx.add_init_script("try{localStorage.setItem('gs-popup-hide',new Date().toISOString().slice(0,10))}catch(e){}")
            page = ctx.new_page()
            for name, path in paths.items():
                page.goto(origin+"/"+path, wait_until="domcontentloaded", timeout=30000)
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(250)
                obs = metrics(page)
                observations[(version,device,name)] = obs
                basename = f"{name}-{device}-{version}.jpg"
                page.screenshot(path=OUT/basename, type="jpeg", quality=87, animations="disabled", timeout=30000)
                audit["screenshots"].append(basename)
                if name=="home":
                    for key, selector in [("pickup",".home-pickup-nav"),("summary",".ledger"),("work",".cases-rail")]:
                        target=page.locator(selector).first
                        if target.count():
                            target.scroll_into_view_if_needed()
                            page.wait_for_timeout(150)
                            fn=f"home-{key}-{device}-{version}.jpg"
                            page.screenshot(path=OUT/fn,type="jpeg",quality=87,animations="disabled")
                            audit["screenshots"].append(fn)
                    page.evaluate("window.scrollTo(0,0)")
                    # Check real hit targets and mocked event dispatch.
                    cta = ".actionbar" if device=="mobile" else ".hero-copy"
                    for sel, wanted in [(cta+' a[href^="tel:"]',["click_call","contact_click"]),
                                        (cta+' a[href*="pf.kakao.com"][href*="/chat"]',["click_kakao","contact_click"]),
                                        (".home-pickup-nav a[data-pickup-key]",["home_pickup_select"])]:
                        try: result=click_test(page,sel,wanted)
                        except Exception as e: result={"expected":wanted,"result":"error","error":str(e)[:220]}
                        audit["browser_tests"].append({"version":version,"device":device,**result})
                    if device=="mobile":
                        page.evaluate("window.scrollTo(0,0)")
                        try:
                            page.locator(".menu > summary").click()
                            open_menu=page.locator(".menu-panel").is_visible()
                            audit["browser_tests"].append({"version":version,"device":device,"expected":"mobile menu","result":"pass" if open_menu else "fail"})
                            page.locator(".menu > summary").click()
                        except Exception as e: audit["warnings"].append("mobile menu "+str(e)[:180])
            ctx.close()
    browser.close()
CSS.write_bytes(new)
server.shutdown()

for device in sizes:
    for name in paths:
        a=observations[("before",device,name)]
        b=observations[("after",device,name)]
        lost=sum(x and not y for x,y in zip(a["visible"],b["visible"]))
        if lost or a["h1"]!=b["h1"] or a["anchor_count"]!=b["anchor_count"] or b["calls"]<a["calls"] or b["kakao"]<a["kakao"]:
            audit["warnings"].append({"page":name,"device":device,"visible_lost":lost,"before_calls":a["calls"],"after_calls":b["calls"],"before_kakao":a["kakao"],"after_kakao":b["kakao"]})
        if b["scroll_width"] > b["width"]+1: audit["warnings"].append({"page":name,"device":device,"horizontal_overflow":b["scroll_width"]-b["width"]})
audit["page_count"] = len(paths)
audit["test_failures"] = sum(t["result"]!="pass" for t in audit["browser_tests"])
(OUT/"audit.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding="utf-8")
labels={"home":"메인","services":"서비스","items":"품목별","cases":"작업사례","price":"비용","estimate":"견적","areas":"출동지역","guide":"가이드","columns":"칼럼","reviews":"후기","faq":"FAQ","about":"업체소개","contact":"연락처","videos":"영상","mattress":"매트리스 상세","office":"사무실 수거","region-detail":"지역 상세","case-detail":"작업 상세"}
lines=["# 강산자원 디자인 검토 — 미배포","",
       "기존 소스로 한 번 오프라인 생성 후 그 산출물의 CSS만 바꿔 비교. 외부 네트워크 및 실제 문의·GA4 송신 차단.",
       "PC 1440×1000 / 모바일 390×844. 외부 폰트 요청도 차단되어 로컬 Noto CJK 대체 글꼴을 사용합니다.",
       "",f"- 생성 HTML: {len(html_files)}개 / 산출물: {len(before)}개",
       "- 산출물 변경: " + ", ".join(changed), f"- 브라우저 테스트 실패/미확인: {audit['test_failures']}",
       f"- 자동 화면 경고: {len(audit['warnings'])}", "- [상세 검수 JSON](audit.json)",""]
for name in list(paths)+["home-pickup","home-summary","home-work"]:
    if f"{name}-pc-before.jpg" not in audit["screenshots"]: continue
    lines.extend(["## "+labels.get(name,name), "",
                  "| 기기 | 변경 전 | 변경 후 |","|---|---|---|"])
    for dev in sizes:
        links=[f"[![{dev} {v}]({name}-{dev}-{v}.jpg)]({name}-{dev}-{v}.jpg)" for v in ("before","after")]
        lines.append("| "+dev+" | "+" | ".join(links)+" |")
    lines.append("")
(OUT/"README.md").write_text("\n".join(lines),encoding="utf-8")
print(json.dumps({k:v for k,v in audit.items() if k!="screenshots"},ensure_ascii=False))
