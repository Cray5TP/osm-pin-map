"""osm-pin-map: one static PNG from OpenStreetMap tiles, with numbered pins, auto-zoom and attribution.

Tile usage policy (https://operations.osmfoundation.org/policies/tiles/) is built in:
identifying User-Agent, on-disk cache, a throttle between requests, a hard cap on new tiles
per map, and an attribution line that cannot be switched off. Not for bulk or prefetching.
"""

from __future__ import annotations

import hashlib
import io
import math
import os
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from platformdirs import user_cache_dir

__version__ = "0.1.0"

TILE = 256
TILE_URL = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
USER_AGENT = "osm-pin-map/0.1 (+https://github.com/Cray5TP/osm-pin-map)"
ATTRIBUTION = "© OpenStreetMap contributors"
PIN_COLOR = (224, 69, 123)
MAX_ZOOM = 17
MARGIN = 90  # px kept free around the outermost pins
FONT_PATH = Path(__file__).parent / "fonts" / "Inter.ttf"  # SIL OFL 1.1, see CREDITS.md
MAX_LAT = 85.0511


def world_px(lat: float, lon: float, zoom: int) -> tuple[float, float]:
    """Web-Mercator pixel position of a point in the whole-world image at this zoom."""
    scale = TILE * 2 ** zoom
    siny = math.sin(math.radians(lat))
    return (lon + 180) / 360 * scale, (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi)) * scale


def check_pins(pins):
    if not pins:
        raise ValueError("need at least one pin")
    for lat, lon in pins:
        if not (-MAX_LAT <= lat <= MAX_LAT and -180 <= lon <= 180):
            raise ValueError(f"pin out of range: {lat},{lon}")


def fit_zoom(pins, size) -> int:
    """Largest zoom (<= MAX_ZOOM) at which all pins fit inside the canvas minus MARGIN. Pure math, no network."""
    check_pins(pins)
    for zoom in range(MAX_ZOOM, 2, -1):
        xs, ys = zip(*(world_px(lat, lon, zoom) for lat, lon in pins))
        if max(xs) - min(xs) <= size[0] - 2 * MARGIN and max(ys) - min(ys) <= size[1] - 2 * MARGIN:
            return zoom
    return 3  # shortcut: pins spanning most of the world are clipped at zoom 3 (no antimeridian wrap)


def _font(px: int, weight: int):
    try:
        f = ImageFont.truetype(str(FONT_PATH), px)
        f.set_variation_by_axes([min(max(px, 14), 32), weight])
        return f
    except (OSError, AttributeError):
        return ImageFont.load_default(px)


class TooManyTiles(RuntimeError):
    pass


class TileSource:
    """Fetches tiles politely: cache first, then one request at a time, `min_interval` s apart."""

    def __init__(self, url=TILE_URL, user_agent=None, cache_dir=None, min_interval=1.0,
                 max_age=7 * 86400, max_new_tiles=48):
        self.url = url
        self.user_agent = user_agent or os.environ.get("OSM_PIN_MAP_UA") or USER_AGENT
        root = Path(cache_dir) if cache_dir else Path(user_cache_dir("osm-pin-map")) / "tiles"
        self.dir = root / hashlib.sha1(url.encode()).hexdigest()[:8]  # one folder per tile server
        self.min_interval, self.max_age, self.max_new_tiles = min_interval, max_age, max_new_tiles
        self.fetched = self.cached = 0
        self._last = 0.0

    def _path(self, z, x, y) -> Path:
        return self.dir / f"{z}_{x}_{y}.png"

    def _fresh(self, path: Path) -> bool:
        return path.exists() and time.time() - path.stat().st_mtime < self.max_age

    def missing(self, tiles) -> list:
        return [t for t in tiles if not self._fresh(self._path(*t))]

    def _download(self, url: str) -> bytes:
        wait = self._last + self.min_interval - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()
        r = requests.get(url, headers={"User-Agent": self.user_agent}, timeout=20)
        r.raise_for_status()  # 403/429 stop the run: never retry a block
        return r.content

    def get(self, z, x, y) -> Image.Image:
        path = self._path(z, x, y)
        if self._fresh(path):
            self.cached += 1
        else:
            data = self._download(self.url.format(z=z, x=x, y=y))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            self.fetched += 1
        return Image.open(path).convert("RGB")


def _tiles_needed(left, top, size, zoom):
    """(canvas tile column, row) pairs; the column may fall outside 0..n-1 when the view wraps the date line."""
    n = 2 ** zoom
    return [(tx, ty) for tx in range(int(left // TILE), int((left + size[0]) // TILE) + 1)
            for ty in range(int(top // TILE), int((top + size[1]) // TILE) + 1) if 0 <= ty < n]


def render(pins, size=(1000, 760), zoom=None, tiles: TileSource | None = None,
           attribution: str = ATTRIBUTION) -> Image.Image:
    """Map image with numbered pins (pin order = number) and the attribution line."""
    if not attribution.strip():
        raise ValueError("attribution must not be empty")
    tiles = tiles or TileSource()
    zoom = zoom or fit_zoom(pins, size)
    check_pins(pins)
    points = [world_px(lat, lon, zoom) for lat, lon in pins]
    cx = (min(p[0] for p in points) + max(p[0] for p in points)) / 2
    cy = (min(p[1] for p in points) + max(p[1] for p in points)) / 2 - 30  # pin heads rise above the tip
    left, top = cx - size[0] / 2, cy - size[1] / 2
    needed = _tiles_needed(left, top, size, zoom)
    n = 2 ** zoom
    todo = len(tiles.missing({(zoom, tx % n, ty) for tx, ty in needed}))
    if todo > tiles.max_new_tiles:  # no bulk downloads: refuse before the first request
        raise TooManyTiles(f"{todo} new tiles needed (limit {tiles.max_new_tiles}); use a smaller --size or lower --zoom")
    base = Image.new("RGB", size)
    for tx, ty in needed:
        base.paste(tiles.get(zoom, tx % n, ty), (round(tx * TILE - left), round(ty * TILE - top)))
    base = ImageEnhance.Color(base).enhance(0.55)  # mute the map so pins read first
    draw = ImageDraw.Draw(base, "RGBA")
    _attribution(draw, size, attribution)
    _pins(draw, [(px - left, py - top) for px, py in points])
    return base


def _attribution(draw, size, text):
    f = _font(16, 500)
    width = f.getlength(text)
    draw.rectangle((size[0] - width - 18, size[1] - 28, size[0], size[1]), fill=(255, 255, 255, 215))
    draw.text((size[0] - width - 9, size[1] - 25), text, font=f, fill=(60, 60, 60))


def _pins(draw, points):
    f = _font(32, 800)
    for i, (x, y) in enumerate(points):
        draw.polygon([(x - 14, y - 34), (x + 14, y - 34), (x, y)], fill=PIN_COLOR)
        draw.ellipse((x - 33, y - 92, x + 33, y - 26), fill=(0, 0, 0, 60))
        draw.ellipse((x - 30, y - 90, x + 30, y - 30), fill=PIN_COLOR, outline=(255, 255, 255), width=5)
        draw.text((x, y - 60), str(i + 1), font=f, fill=(255, 255, 255), anchor="mm")
