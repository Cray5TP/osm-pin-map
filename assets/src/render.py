"""Renders the README stills from the HTML files. Run build.py first, then: python render.py (GIFs: gif.py)."""
import pathlib, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent
SIZES = {"hero": (1280, 640), "results": (1280, 560), "fig1": (1280, 560), "fig2": (1280, 560), "fig3": (1280, 560), "fig4": (1280, 560)}

if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(device_scale_factor=2)
        for n in sys.argv[1:] or SIZES:
            w, h = SIZES[n]
            page.set_viewport_size({"width": w, "height": h})
            page.goto((HERE / f"{n}.html").as_uri())
            page.wait_for_load_state("networkidle")
            page.evaluate("document.fonts.ready")
            page.screenshot(path=str(OUT / f"{n}.png"), clip={"x": 0, "y": 0, "width": w, "height": h})
            print("wrote", OUT / f"{n}.png")
        b.close()
