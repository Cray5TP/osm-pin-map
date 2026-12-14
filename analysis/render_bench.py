"""Real tile downloads, kept small and polite: 2 demo maps, throttle 1 s, cold then warm cache.
Writes analysis/render_bench.json and the demo PNGs in assets/. Re-running costs 0 requests while the cache is fresh."""
import json
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import osm_pin_map as m
from osm_pin_map.__main__ import read_pins

CACHE = HERE / "out" / "tiles"  # gitignored
SIZE = (800, 600)
res = {"size": SIZE, "min_interval_s": 1.0, "user_agent": m.USER_AGENT, "maps": {}}
for name in ("lisbon_cafes", "kyoto_temples"):
    pins = read_pins(HERE.parent / "examples" / f"{name}.pins")
    src = m.TileSource(cache_dir=CACHE, min_interval=1.0)
    t = time.perf_counter()
    img = m.render(pins, SIZE, tiles=src)
    first = time.perf_counter() - t
    img.save(HERE.parent / "assets" / f"{name}.png")
    warm = []
    for _ in range(7):
        w = m.TileSource(cache_dir=CACHE)
        t = time.perf_counter()
        m.render(pins, SIZE, tiles=w)
        warm.append(time.perf_counter() - t)
        assert w.fetched == 0
    res["maps"][name] = {"pins": len(pins), "zoom": m.fit_zoom(pins, SIZE), "tiles_downloaded": src.fetched,
                         "tiles_from_cache_first_run": src.cached,
                         "first_run_s": round(first, 2), "warm_median_s": round(statistics.median(warm), 3),
                         "warm_runs": 7, "warm_tiles_fetched": 0}
res["total_tiles_downloaded"] = sum(v["tiles_downloaded"] for v in res["maps"].values())
(HERE / "render_bench.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
