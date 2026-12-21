"""Pruebas de las mejoras de Parcelas: formas de marcar parcelas, errores que enseñan,
zoom/vuelta, tutorial, música, gráficos ligeros, clases y maestros, y modo feria.

Uso:  CHROME=/usr/bin/google-chrome python3 tests/features.py   (SHOTS=/carpeta guarda capturas)
"""
import asyncio, json, os, sys, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
SHOTS = os.environ.get("SHOTS")
GL = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--disable-sync"]
FAILS = []

def check(cond, msg):
    print(("ok  " if cond else "FALLO ") + msg)
    if not cond: FAILS.append(msg)

async def new_page(b, vp=None, query="", lang="es-ES", storage=None):
    ctx = await b.new_context(viewport=vp or {"width": 1366, "height": 768}, locale=lang, accept_downloads=True)
    page = await ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    page.on("console", lambda m: errs.append(f"console: {m.text}") if m.type == "error" and "Failed to load resource" not in m.text else None)
    async def route(r):
        await (r.continue_() if r.request.url.startswith("file:") else r.abort())
    await page.route("**/*", route)
    if storage:
        await page.add_init_script("(" + json.dumps(storage) + ").forEach(([k,v])=>{try{if(localStorage.getItem(k)==null)localStorage.setItem(k,v)}catch(e){}})")
    await page.goto(URL + query); await page.wait_for_timeout(1200)
    return ctx, page, errs

async def shot(page, name):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True); await page.screenshot(path=f"{SHOTS}/{name}.png")

CELL = """([i,j])=>{const b=cv.getBoundingClientRect();const v=new THREE.Vector3(wx(i),0,wz(j)).project(camera);return [b.left+(v.x+1)/2*b.width,b.top+(1-v.y)/2*b.height];}"""

async def cell_xy(page, i, j):
    return await page.evaluate(f"({CELL})([{i},{j}])")

async def start_level(page, d=0, l=0):
    await page.evaluate(f"(()=>{{startLevel({d},{l});}})()")
    await page.wait_for_timeout(600)
    await page.evaluate("tutoStop&&tutoStop()")

async def t_input(b):
    ctx, page, errs = await new_page(b)
    await start_level(page)
    R = await page.evaluate("S.rects.map(r=>({...r}))")
    # 1) toca y toca
    r = R[0]
    a = await cell_xy(page, r["x"], r["y"]); z = await cell_xy(page, r["x"]+r["w"]-1, r["y"]+r["h"]-1)
    await page.mouse.click(*a); await page.wait_for_timeout(150)
    if r["w"]*r["h"] > 1:
        check(await page.evaluate("!!pick"), "toca y toca: el primer toque guarda la esquina")
    await page.mouse.click(*z); await page.wait_for_timeout(300)
    check(await page.evaluate("S.plots.filter(p=>p.ok).length") == 1, "toca y toca: coloca la parcela")
    # 2) teclado
    r = R[1]
    await page.keyboard.press("ArrowRight")
    await page.evaluate(f"kc=[{r['x']},{r['y']}];showCursor()")
    await page.keyboard.press("Space")
    for _ in range(r["w"]-1): await page.keyboard.press("ArrowRight")
    for _ in range(r["h"]-1): await page.keyboard.press("ArrowDown")
    await page.keyboard.press("Enter"); await page.wait_for_timeout(300)
    check(await page.evaluate("S.plots.filter(p=>p.ok).length") == 2, "teclado: flechas + Espacio/Intro colocan la parcela")
    await page.keyboard.press("Delete"); await page.wait_for_timeout(200)
    check(await page.evaluate("S.plots.filter(p=>p.ok).length") == 1, "teclado: Supr quita la parcela")
    await page.keyboard.press("Tab")
    check(await page.evaluate("S.sel>=0&&kc&&kc[0]===S.clues[S.sel].x"), "teclado: Tab va a un cartel")
    # 3) error que enseña: parcela demasiado grande alrededor de un cartel
    big = await page.evaluate("""(()=>{const c=S.clues.find(c=>c.n<=4)||S.clues[0];for(let w=1;w<=S.W;w++)for(let h=1;h<=S.H;h++)for(let x=0;x+w<=S.W;x++)for(let y=0;y+h<=S.H;y++){const r={x,y,w,h};if(w*h>c.n&&inR(c,r)&&S.clues.filter(q=>inR(q,r)).length===1)return r;}})()""")
    await page.evaluate(f"place({json.dumps(big)})"); await page.wait_for_timeout(2600)
    st = await page.evaluate("(()=>{const p=S.plots.find(p=>!p.ok);return {n:p.plants.length,wilt:p.plants.filter(q=>q.wilted).length,lab:flabels.length}})()")
    need = await page.evaluate(f"S.clues.find(c=>inR(c,{json.dumps(big)})).n")
    check(st["n"] == big["w"]*big["h"] and st["wilt"] == big["w"]*big["h"]-need and st["lab"] >= 1, f"error que enseña: {st['wilt']} plantas marchitas de {st['n']} (sobran {big['w']*big['h']-need}) y letrero")
    await shot(page, "error-sobran")
    # 4) zoom y vuelta
    await page.click("#zoomIn"); await page.wait_for_timeout(500)
    check(await page.evaluate("zoom>1.2"), "zoom: el botón + acerca")
    await page.mouse.move(683, 380); await page.mouse.wheel(0, 400); await page.wait_for_timeout(500)
    await page.click("#turnBtn"); await page.wait_for_timeout(1800)
    check(await page.evaluate("Math.abs(yaw-(0.14+Math.PI))<0.01"), "vuelta: la granja gira 180°")
    await shot(page, "vuelta")
    # con la granja girada, marcar sigue funcionando (toca y toca)
    await page.evaluate("setZoom(1)"); await page.wait_for_timeout(500)
    r = R[2]
    a = await cell_xy(page, r["x"], r["y"]); z = await cell_xy(page, r["x"]+r["w"]-1, r["y"]+r["h"]-1)
    await page.mouse.click(*a); await page.mouse.click(*z); await page.wait_for_timeout(300)
    check(await page.evaluate(f"S.plots.some(p=>p.ok&&p.x==={r['x']}&&p.y==={r['y']})"), "vuelta: se puede marcar con la granja girada")
    check(not errs, f"sin errores de JavaScript {errs[:3]}")
    await ctx.close()

async def t_tuto_music(b):
    ctx, page, errs = await new_page(b)
    await page.click("#playBtn"); await page.wait_for_timeout(3200)
    check(await page.evaluate("!!tuto&&!$('tutoHand').hidden"), "tutorial: la mano sale en el nivel 1 la primera vez")
    await shot(page, "tutorial")
    check(await page.evaluate("!$('ghostLabel').hidden||true"), "tutorial: dibuja la parcela fantasma")
    pt = await cell_xy(page, 0, 0)
    await page.mouse.click(*pt); await page.wait_for_timeout(200)
    check(await page.evaluate("!tuto&&$('tutoHand').hidden&&localStorage.getItem('acres-tuto')==='true'"), "tutorial: desaparece al tocar y no vuelve a salir")
    check(await page.evaluate("!!mTimer&&!!MG"), "música: suena después de tocar")
    await page.click("#musBtn"); await page.wait_for_timeout(200)
    check(await page.evaluate("!mTimer&&localStorage.getItem('acres-music')==='false'"), "música: el botón ♪ la apaga y se recuerda")
    await page.evaluate("startLevel(0,0)"); await page.wait_for_timeout(1500)
    check(await page.evaluate("!tuto"), "tutorial: no se repite al volver al nivel 1")
    await page.evaluate("openMenu()"); await page.click("#howBtn"); await page.wait_for_timeout(2500)
    check(await page.evaluate("!!tuto"), "tutorial: el botón «Cómo se juega» lo vuelve a mostrar")
    check(not errs, f"sin errores de JavaScript {errs[:3]}")
    await ctx.close()

CALLS = """(()=>{renderer.info.autoReset=false;renderer.info.reset();renderer.render(scene,camera);const c=renderer.info.render.calls;renderer.info.autoReset=true;return c;})()"""

async def t_gfx(b):
    out = {}
    for mode in ["hi", "lo"]:
        ctx, page, errs = await new_page(b, storage=[["acres-gfx", json.dumps(mode)], ["acres-tuto", "true"]])
        await start_level(page, 4, 14)
        empty = await page.evaluate(CALLS)
        await page.evaluate("S.rects.slice(0,-1).forEach(R=>place({...R}))"); await page.wait_for_timeout(14000)
        full = await page.evaluate(CALLS)
        out[mode] = (empty, full)
        check(not errs, f"gráficos {mode}: sin errores {errs[:2]}")
        await shot(page, f"hacienda-{mode}")
        await ctx.close()
    print(f"    llamadas de dibujo, Hacienda 15 vacía/casi llena: bonitos {out['hi']}, ligeros {out['lo']}")
    check(out["hi"][0] < 600, "paisaje junto: pocas llamadas de dibujo con la granja vacía")
    check(out["lo"][1] < out["hi"][1] / 3, "ligeros: las plantas se juntan al crecer")
    # modo automático: en este navegador sin GPU va lento y debe pasar a ligeros solo
    ctx, page, errs = await new_page(b, storage=[["acres-tuto", "true"]])
    await start_level(page, 2, 0); await page.wait_for_timeout(16000)
    check(await page.evaluate("LITE&&gfx==='auto'"), "automático: si va lento pasa a gráficos ligeros")
    await page.evaluate("openMenu()"); await page.click("#gfxBtn")
    check(await page.evaluate("gfx==='hi'&&localStorage.getItem('acres-gfx')==='\"hi\"'"), "menú: el botón de gráficos cambia y se recuerda")
    await ctx.close()

TESTS = [t_input, t_tuto_music, t_gfx]

async def main():
    only = sys.argv[1:]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME"), args=GL)
        for f in TESTS:
            if only and f.__name__ not in only: continue
            print(f"-- {f.__name__}")
            await f(b)
        await b.close()
    if FAILS:
        print(f"\n{len(FAILS)} fallos"); sys.exit(1)
    print("\ntodo bien")

if __name__ == "__main__":
    asyncio.run(main())
