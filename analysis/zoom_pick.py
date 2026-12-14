"""Offline (no network): auto-zoom on random synthetic pin sets. Writes analysis/zoom_pick.json."""
import json
import platform
import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import osm_pin_map as m

N, SEED = 10000, 20261214
SIZES = [(800, 600), (1000, 760), (1200, 630), (600, 600)]
rng = random.Random(SEED)
sets = []
for _ in range(N):
    lat, lon = rng.uniform(-60, 60), rng.uniform(-170, 170)
    span = 10 ** rng.uniform(-3.5, 0.3)  # ~30 m to ~2 degrees: city blocks to a region
    pins = [(lat + rng.uniform(0, span), lon + rng.uniform(0, span)) for _ in range(rng.randint(1, 8))]
    sets.append((pins, rng.choice(SIZES)))


def inside(pins, size, z):
    """Pins, pin heads (33 px radius, 92 px tall) and a MARGIN-free border all inside, mirroring render()."""
    pts = [m.world_px(a, b, z) for a, b in pins]
    cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2 - 30
    l, t = cx - size[0] / 2, cy - size[1] / 2
    xs, ys = [p[0] - l for p in pts], [p[1] - t for p in pts]
    gaps = (min(xs) - 33, size[0] - max(xs) - 33, min(ys) - 92, size[1] - max(ys))
    return min(gaps)  # px between the outermost pin graphic and the canvas edge


picked, worst, t0 = [], [], time.perf_counter()
for pins, size in sets:
    picked.append(m.fit_zoom(pins, size))
pick_ms = (time.perf_counter() - t0) / N * 1000
clipped_at_floor = 0
for (pins, size), z in zip(sets, picked):
    g = inside(pins, size, z)
    if z == 3 and g < 0:
        clipped_at_floor += 1
    else:
        worst.append(g)
hist = {z: picked.count(z) for z in sorted(set(picked))}
fixed = {f"fixed_zoom_{z}": sum(inside(p, s, z) < 0 for p, s in sets) for z in (14, 15, 16, 17)}
res = {
    "sets": N, "seed": SEED, "sizes": SIZES, "pin_counts": "1-8", "span_deg": "10^-3.5 .. 10^0.3",
    "pick_ms_per_set": round(pick_ms, 4),
    "pins_inside_with_margin": f"{sum(g >= 0 for g in worst)}/{len(worst)}",
    "min_gap_px": round(min(worst), 1), "median_gap_px": round(statistics.median(worst), 1),
    "hit_zoom_floor_3": clipped_at_floor, "zoom_histogram": hist,
    "sets_clipped_by_a_fixed_zoom": fixed,
    "machine": platform.processor() or platform.machine(), "python": platform.python_version(),
}
Path(__file__).with_name("zoom_pick.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
