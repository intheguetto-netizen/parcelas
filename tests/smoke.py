"""Prueba rápida de Parcelas / Array Acres.

Abre index.html en Chrome sin pantalla (escritorio y móvil), entra en el nivel 1,
marca una parcela arrastrando con el ratón, coloca el resto con la solución y
comprueba que sale la pantalla de victoria sin errores de JavaScript.
También comprueba que, sin WebGL, sale el aviso en lugar de una pantalla vacía.

Uso:  python3 tests/smoke.py            (necesita: pip install playwright)
      CHROME=/usr/bin/google-chrome python3 tests/smoke.py
      SHOTS=/tmp/capturas python3 tests/smoke.py   (guarda capturas)
"""
import asyncio, os, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
SHOTS = os.environ.get("SHOTS")
GL = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]

async def offline(page):
    # Solo archivos locales: las fuentes de Google fallan y el juego usa las de reserva.
    async def route(r):
        await (r.continue_() if r.request.url.startswith("file:") else r.abort())
    await page.route("**/*", route)

def watch(page, errs):
    page.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    page.on("console", lambda m: errs.append(f"console: {m.text}")
            if m.type == "error" and "Failed to load resource" not in m.text else None)

async def shot(page, name):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        await page.screenshot(path=f"{SHOTS}/{name}.png")

async def play(browser, name, viewport, lang):
    page = await browser.new_page(viewport=viewport, locale=lang)
    errs = []; watch(page, errs); await offline(page)
    await page.goto(URL); await page.wait_for_timeout(1200)
    assert await page.is_visible("#menu"), "no se ve el menú"
    await shot(page, f"{name}-menu")
    await page.click("#playBtn"); await page.wait_for_timeout(700)
    await shot(page, f"{name}-level")
    pts = await page.evaluate("""()=>{const R=S.rects[0],b=cv.getBoundingClientRect();
      const pr=(i,j)=>{const v=new THREE.Vector3(wx(i),0,wz(j)).project(camera);return [b.left+(v.x+1)/2*b.width,b.top+(1-v.y)/2*b.height];};
      return [pr(R.x,R.y),pr(R.x+R.w-1,R.y+R.h-1)];}""")
    await page.mouse.move(*pts[0]); await page.mouse.down()
    await page.mouse.move(*pts[1], steps=6); await page.mouse.up()
    await page.wait_for_timeout(300)
    assert await page.evaluate("S.plots.filter(p=>p.ok).length") == 1, "el arrastre no colocó una parcela correcta"
    await page.evaluate("S.rects.slice(1).forEach(R=>place({...R}))")
    await page.wait_for_timeout(5500)
    await shot(page, f"{name}-win")
    assert await page.evaluate("S.won") and await page.is_visible("#win"), "no salió la victoria"
    assert await page.evaluate("stars['0-0']") == 3, "no se guardaron 3 estrellas"
    assert not errs, errs
    print(f"ok  {name} ({lang})")
    await page.close()

async def no_webgl(p):
    exe = os.environ.get("CHROME")
    b = await p.chromium.launch(executable_path=exe, args=["--disable-webgl", "--disable-3d-apis"])
    page = await b.new_page(); await offline(page)
    await page.goto(URL); await page.wait_for_timeout(800)
    txt = await page.inner_text("body")
    await shot(page, "no-webgl")
    assert "no puede arrancar" in txt or "can't start" in txt, "sin WebGL no aparece el aviso"
    print("ok  aviso sin WebGL")
    await b.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME"), args=GL)
        await play(b, "escritorio", {"width": 1366, "height": 768}, "es-ES")
        await play(b, "movil", {"width": 390, "height": 844}, "en-US")
        await b.close()
        await no_webgl(p)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except AssertionError as e:
        print("FALLO:", e); sys.exit(1)
