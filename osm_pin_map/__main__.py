"""CLI: python -m osm_pin_map out.png --pin lat,lon --pin lat,lon [--zoom N] [--size WxH]"""

import argparse
from pathlib import Path

from . import ATTRIBUTION, TILE_URL, TileSource, render


def read_pins(path: Path):
    """One 'lat,lon' per line; text after '#' is a comment."""
    rows = (line.split("#")[0].strip() for line in path.read_text(encoding="utf8").splitlines())
    return [tuple(float(v) for v in r.split(",")[:2]) for r in rows if r]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="osm-pin-map", description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("--pin", action="append", default=[], help="lat,lon (order = pin number)")
    ap.add_argument("--pins-file", type=Path, help="text file, one lat,lon per line")
    ap.add_argument("--zoom", type=int, help="default: largest zoom (max 17) with all pins inside")
    ap.add_argument("--size", default="1000x760")
    ap.add_argument("--tile-url", default=TILE_URL, help="tile server template with {z}/{x}/{y}")
    ap.add_argument("--user-agent", help="identify your app (env OSM_PIN_MAP_UA also works)")
    ap.add_argument("--cache-dir", type=Path, help="default: your user cache dir")
    ap.add_argument("--min-interval", type=float, default=1.0, help="seconds between tile requests (default 1)")
    ap.add_argument("--max-new-tiles", type=int, default=48, help="refuse maps needing more uncached tiles")
    ap.add_argument("--attribution", default=ATTRIBUTION, help="line drawn on the map (cannot be empty)")
    a = ap.parse_args(argv)
    pins = [tuple(float(v) for v in p.split(",")[:2]) for p in a.pin]
    if a.pins_file:
        pins += read_pins(a.pins_file)
    size = tuple(int(v) for v in a.size.lower().split("x"))
    src = TileSource(a.tile_url, a.user_agent, a.cache_dir, a.min_interval, max_new_tiles=a.max_new_tiles)
    render(pins, size, a.zoom, src, a.attribution).save(a.out)
    print(f"{a.out}  (tiles: {src.fetched} downloaded, {src.cached} from cache)")


if __name__ == "__main__":
    main()
