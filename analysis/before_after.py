"""Before/after for osm-pin-map: a list of coordinates vs the map image the CLI draws from it.

  python analysis/before_after.py        (fetches about a dozen OpenStreetMap tiles on the first run, then uses the cache)
"""
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

W, PAD, PH = 1600, 40, 620  # canvas width, padding, panel image height
BG, PANEL, FG, DIM = (24, 24, 27), (39, 39, 42), (244, 244, 245), (161, 161, 170)


def _font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / name), size)


def grid(imgs, cols=2, w=380, h=300):
    """Tile images into a grid of cells (each fitted into w x h on white)."""
    rows = -(-len(imgs) // cols)
    g = Image.new("RGB", (cols * w, rows * h), "white")
    for i, im in enumerate(imgs):
        im = im.convert("RGB")
        im.thumbnail((w - 8, h - 8))
        g.paste(im, ((i % cols) * w + (w - im.width) // 2, (i // cols) * h + (h - im.height) // 2))
    return g


def compose(before, after, cap_before, cap_after, out):
    """Two labelled panels on a dark background, a short caption under each."""
    pw = (W - 3 * PAD) // 2
    ims = []
    for im in (before, after):
        im = im.convert("RGB")
        im.thumbnail((pw - 24, PH - 24))
        ims.append(im)
    ph = max(im.height for im in ims) + 24
    canvas = Image.new("RGB", (W, PAD + 70 + ph + 120), BG)
    d = ImageDraw.Draw(canvas)
    for k, (im, label, cap, col) in enumerate(zip(ims, ("Before", "After"), (cap_before, cap_after),
                                                  ((239, 120, 70), (52, 211, 153)))):
        x = PAD + k * (pw + PAD)
        d.text((x, PAD), label, font=_font(34, True), fill=col)
        d.rounded_rectangle((x, PAD + 70, x + pw, PAD + 70 + ph), 12, fill=PANEL)
        canvas.paste(im, (x + (pw - im.width) // 2, PAD + 70 + (ph - im.height) // 2))
        d.multiline_text((x, PAD + 70 + ph + 18), "\n".join(textwrap.wrap(cap, 62)), font=_font(19), fill=DIM, spacing=6)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)

ROOT = Path(__file__).resolve().parents[1]
PINS = ROOT / "examples" / "lisbon_cafes.pins"
out = Path(tempfile.mkdtemp()) / "map.png"
r = subprocess.run([sys.executable, "-m", "osm_pin_map", str(out), "--pins-file", str(PINS), "--size", "800x600"],
                   cwd=ROOT, capture_output=True, text=True, check=True)

lines = PINS.read_text(encoding="utf-8").splitlines()
src = Image.new("RGB", (760, 34 * len(lines) + 30), (30, 30, 33))
d = ImageDraw.Draw(src)
mono = ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSansMono.ttf"), 18)
for i, line in enumerate(lines):
    d.text((16, 14 + i * 34), line[:60], font=mono, fill=(220, 220, 224))
compose(src, Image.open(out),
        f"Input: examples/lisbon_cafes.pins, {len(lines) - 1} made-up coordinates, no picture of where they are",
        "Output of python -m osm_pin_map: numbered pins on OpenStreetMap tiles, zoom picked, attribution included",
        ROOT / "assets" / "before-after.png")
