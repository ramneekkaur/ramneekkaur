"""Optional: takes a still picture of each monthly header for the README gallery.

Needs Playwright and Chrome (pip install playwright Pillow; playwright install chromium).
You only need it if you change the artwork; the pictures are already in assets/months.

    python3 scripts/make_thumbs.py assets/months
"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seasons as SE
from PIL import Image
from playwright.async_api import async_playwright

DIR = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "assets/months")
# the moment of the 40-second day to show for each month (fraction of the cycle),
# chosen so the month's own detail is visible: night for the sky details, day for the rest
MOMENT = {1: .84, 2: .25, 3: .3, 4: .3, 5: .26, 6: .3, 7: .84, 8: .84, 9: .8, 10: .8, 11: .16, 12: .8}


async def main():
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {}
        browser = await p.chromium.launch(**kw)
        page = await browser.new_page(viewport={"width": 1000, "height": 330}, device_scale_factor=.6)
        for m in range(1, 13):
            t = SE.tmap_factory(SE.SUNSET[m])(MOMENT[m]) * 40
            await page.goto(f"file://{DIR}/header-{m:02d}.svg")
            await page.wait_for_timeout(2600)            # let the fade-in of the text finish
            await page.evaluate(f"(()=>{{const s=document.documentElement; s.pauseAnimations(); s.setCurrentTime({t});}})()")
            await page.wait_for_timeout(200)
            png = os.path.join(DIR, f".thumb-{m:02d}.png")
            await page.screenshot(path=png, omit_background=True)
            Image.open(png).save(os.path.join(DIR, f"thumb-{m:02d}.webp"), quality=86, method=6)
            os.remove(png)
        await browser.close()
    print("saved 12 thumbnails in", DIR)

asyncio.run(main())
