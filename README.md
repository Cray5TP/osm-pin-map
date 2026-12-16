<p align="center"><img src="assets/hero.png" alt="osm-pin-map: numbered pins on an OpenStreetMap image, zoom picked for you. 20 ms warm render, 0 tile requests." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-15_passing-00a888?style=flat-square" alt="15 tests passing">
  <img src="https://img.shields.io/badge/OSM_tile_policy-built_in-e76624?style=flat-square" alt="OSM tile policy built in">
</p>

<h1 align="center">🗺️ 10,000 random pin sets, 0 pins cut off.<br>Warm cache: 20 ms, 0 requests.</h1>

<h3 align="center">One small Python module that turns OpenStreetMap tiles into a single PNG with numbered pins, picks the zoom for you and always prints the attribution.<br>Measured offline on 10,000 synthetic pin sets and with 24 real tiles, fetched politely.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>✅ 10,000 / 10,000</h2><b>pin sets fit with margin</b><br><sub>a fixed zoom 15 cut pins off in 42% of them</sub></td>
<td align="center" width="33%"><h2>⚡ 20 ms</h2><b>render from the tile cache</b><br><sub>cold: 11.5 s for 12 tiles at a 1 s throttle</sub></td>
<td align="center" width="33%"><h2>🛡️ 48 tiles</h2><b>hard cap per map</b><br><sub>refused before the first request, no bulk fetching</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#%EF%B8%8F-limits">⚠️ Limits</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Two demo maps: Lisbon coffee stops and a Kyoto temple walk, both made-up pins" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="Auto-zoom walks down from zoom 17 until the pin span fits inside the canvas minus the margin" width="88%"></p>

## 🙋 New here?

Sometimes you need a small map picture with numbered markers, for example "stops 1 to 4 of a walk" in a blog post or a report. Many tools for this need a paid key, or download too many map pieces from the free OpenStreetMap server, which is run by volunteers. `osm-pin-map` takes a list of coordinates, picks the right zoom so every marker is visible, downloads only the few map pieces it needs (slowly and politely), saves them for next time, and writes one PNG. It is for anyone who wants a quick, free map image without being rude to a free service. The headline "0 pins cut off" means that in 10,000 random tests, no marker ever fell outside the picture or onto the edge. "20 ms, 0 requests" means that once the map pieces are saved, redrawing takes a fiftieth of a second and uses no internet.

### 📖 Words used here

- **OpenStreetMap (OSM)**: a free world map made by volunteers, like a Wikipedia for maps.
- **Tile**: a small square map picture (256 pixels). A big map is made by putting many tiles side by side.
- **Tile server / tile policy**: the computer that hands out the tiles, and its rules for fair use (identify yourself, save tiles, do not ask too fast).
- **Zoom level**: how close the map is. A small number shows a country, a big number shows streets. This tool goes from 3 to 17.
- **Auto-zoom / fit**: the tool picks the biggest zoom at which all pins still fit in the picture with some space around them.
- **Pin / coordinates (`lat,lon`)**: a marker on the map, and its position given as latitude (north-south) and longitude (east-west).
- **Cache / cold / warm**: a saved copy of the tiles on your disk. Cold means nothing is saved yet and everything must be downloaded; warm means the tiles are already saved.
- **Throttle**: deliberately waiting between requests (here 1 second) so the server is not overloaded.
- **Request / 403 / 429**: a request is asking the server for a tile. 403 and 429 are the server's way of saying "you are blocked" or "slow down"; the tool stops when it sees them.
- **User-Agent**: a short text that tells the server which program is asking. The policy asks you to give a real one.
- **Attribution**: the visible credit line "© OpenStreetMap contributors" that must stay on the map.
- **Web Mercator**: the map projection that puts the round Earth onto a flat picture; it is what web maps use.
- **Meridian (180th)**: the line where longitude wraps around from east to west on the far side of the Earth; pins that cross it are not handled.
- **Retina (`@2x`)**: extra sharp map tiles for high-resolution screens; not supported here.
- **Bounding box / span**: the smallest rectangle that contains all pins, and its size.
- **PNG**: a common image file type.
- **ms / median / seed**: a thousandth of a second; the middle value of many runs; a number that makes random tests repeatable.
- **Mock / offline test**: a test that fakes the download so it runs without internet.
- **pip / pytest**: the Python installer, and the tool that runs the automatic checks.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the four made-up coordinates in `examples/lisbon_cafes.pins`. Right: the image `python -m osm_pin_map` draws from them (OpenStreetMap tiles, attribution included). Regenerate with `python analysis/before_after.py`.

## 🤔 Why

Most static-map helpers either need an API key or hammer the public tile server. This one does neither: it asks for the 10 to 20 tiles your map needs, one at a time, remembers them on disk, and refuses to go further than a small cap. You give it `lat,lon` pairs; the pin number is the order.

| You want | Use |
|---|---|
| A map with numbered pins, zoom chosen for you | `python -m osm_pin_map out.png --pins-file places.pins` |
| A different tile server | `--tile-url "https://tiles.example.org/{z}/{x}/{y}.png"` |
| Your own User-Agent | `--user-agent "my-app/1.0 (me@example.org)"` or env `OSM_PIN_MAP_UA` |
| A cache folder of your choice | `--cache-dir PATH` (default: your user cache dir) |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="First run downloads 12 tiles in 15 s, second run reads 12 tiles from cache in 0.6 s" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/osm-pin-map
cd osm-pin-map
pip install .            # needs requests, Pillow >= 10.1, platformdirs
osm-pin-map lisbon.png --pins-file examples/lisbon_cafes.pins --size 800x600
```

As a library:

```python
import osm_pin_map as m

src = m.TileSource(user_agent="my-app/1.0 (me@example.org)")   # cache + throttle live here
m.render([(38.7110, -9.1395), (38.7139, -9.1334)], (800, 600), tiles=src).save("map.png")
print(src.fetched, src.cached)                                   # tiles downloaded / read from cache
```

## 📊 Results

Everything below was run on one Windows PC (AMD Ryzen, Python 3.12.8, Pillow 13.0.0) on 2026-12-14. Raw numbers: [analysis/zoom_pick.json](analysis/zoom_pick.json) and [analysis/render_bench.json](analysis/render_bench.json).

<table>
<tr>
<td width="50%"><img src="assets/fig1.png" alt="Zoom levels chosen on 10,000 simulated pin sets"><br><sub><b>Fig. 1</b> Zoom picked for 10,000 simulated pin sets: 4,304 reached the max zoom 17, the rest spread over 7 to 16.</sub></td>
<td width="50%"><img src="assets/fig2.png" alt="Share of simulated sets cut off by a fixed zoom"><br><sub><b>Fig. 2</b> A fixed zoom cuts pins off in 35% (zoom 14) to 56% (zoom 17) of the same sets. Auto-zoom: 0.</sub></td>
</tr>
<tr>
<td width="50%"><img src="assets/fig3.png" alt="Cold versus warm render time"><br><sub><b>Fig. 3</b> First run 11.5 s each (12 tiles, 1 s throttle), cached run 19 to 20 ms (median of 7, 0 requests).</sub></td>
<td width="50%"><img src="assets/fig4.png" alt="What the tile policy guard does"><br><sub><b>Fig. 4</b> The policy guard: User-Agent, cache, throttle, tile cap, attribution, custom server.</sub></td>
</tr>
</table>

- **Auto-zoom (simulated, offline, `python analysis/zoom_pick.py`)**: 10,000 random pin sets, seed 20261214, 1 to 8 pins, spans from about 30 m to 2 degrees, four canvas sizes. All 10,000 end up with every pin graphic inside the canvas; the smallest gap between a pin and the edge was 28 px (median 128.5 px). The floor (zoom 3) was never reached. One pick takes about 0.014 ms.
- **Download and cache (real tiles, `python analysis/render_bench.py`)**: two 800x600 maps with 4 made-up pins each, 12 tiles each, 1 s between requests. Cold 11.5 s per map; warm 19 to 20 ms, 0 tiles fetched. In total 36 tiles were requested while building this repo (24 for the benchmark, 12 for the terminal GIF).

**How to read the numbers.** Pin sets that fit: the good value is all of them (10,000 / 10,000); compare it with a fixed zoom, which cut pins off in 35% to 56% of the same sets. The smallest gap between a pin and the edge (28 px, median 128.5 px) should stay above zero; it shows pins are never touching the border. Render time: cold is slow on purpose (about 1 s per tile, to be kind to the server), and warm is fast (about 20 ms). If the warm time is slow or "tiles fetched" is not 0 on a repeat run, the cache is not working. Tiles requested should stay far below the 48-tile cap.

## ⚙️ How it works

1. **Zoom.** `fit_zoom` projects the pins to Web-Mercator pixels and returns the largest zoom (max 17) whose pin span fits in `canvas - 2 x 90 px`. Pure math, no network.
2. **Tiles.** The view needs about 10 to 20 tiles. Cached tiles younger than 7 days are reused; the rest are fetched one at a time, 1 s apart, with your User-Agent. If more than `--max-new-tiles` (48) would be needed, it stops before the first request. A 403 or 429 aborts the run; nothing retries a block.
3. **Draw.** Tiles are pasted, desaturated a little so pins stand out, then numbered pins and the `© OpenStreetMap contributors` strip are drawn. The strip cannot be switched off; you may change its text but not empty it.

### OSM tile usage policy

The public server at `tile.openstreetmap.org` is run by volunteers and has a [usage policy](https://operations.osmfoundation.org/policies/tiles/). This tool follows it by default: a valid identifying User-Agent, a local cache, a low request rate, visible attribution, no bulk prefetching. For anything larger than a handful of maps, use your own tile server or a commercial provider and pass `--tile-url`. Setting `--min-interval 0` or a huge `--max-new-tiles` is possible but then policy compliance is your job.

## ⚠️ Limits

- Raster tiles from one server are drawn at their native 256 px size; zoom 17 is the cap, and there is no retina (`@2x`) support.
- Pins that straddle the 180th meridian are not handled by `fit_zoom` (the zoom picker measures a plain bounding box); tile wrap-around is drawn correctly only when you pass `--zoom`.
- Pin spans larger than most of the world are clipped at zoom 3.
- The warm-cache number (about 20 ms) excludes Python start-up: the CLI run in the terminal GIF took 0.57 s end to end.
- The cold numbers depend on your network. Mine were 11.5 s (library, 12 tiles) and 15 s (CLI, same 12 tiles, includes start-up).
- The auto-zoom figures use synthetic random pins, so the share of cut-off sets for a fixed zoom depends on how I chose the spans; the "0 cut off" part does not.
- No route lines, no clustering, no labels beyond the number.

## 🛠️ Tests

```sh
pip install -e .[test]
python -m pytest -q          # 15 tests, offline (tile download is mocked)
```

## ⭐ If this helped

A star helps others find it. Map data is © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). See [CREDITS.md](CREDITS.md).

## 📄 License

MIT for the code. The bundled Inter font is under the SIL OFL 1.1. Map tiles are ODbL data from OpenStreetMap; keep the attribution.
