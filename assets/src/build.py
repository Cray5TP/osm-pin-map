"""Writes the README figure HTML from the measured JSON files in ../../analysis, then run: python render.py && python gif.py"""
import json
import pathlib
import sys
_wt = pathlib.Path.write_text
pathlib.Path.write_text = lambda self, data, **k: _wt(self, data, encoding='utf8')

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import osm_pin_map as m
from osm_pin_map.__main__ import read_pins

Z = json.loads((ROOT / "analysis/zoom_pick.json").read_text())
B = json.loads((ROOT / "analysis/render_bench.json").read_text())
L, K = B["maps"]["lisbon_cafes"], B["maps"]["kyoto_temples"]
cap = (ROOT / "analysis/cli_capture.txt").read_text().splitlines()
N = Z["sets"]
head = '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>%s</style></head><body>'
pct = lambda v: round(100 * v / N)
fixed = {int(k.split("_")[-1]): v for k, v in Z["sets_clipped_by_a_fixed_zoom"].items()}
hist = {int(k): v for k, v in Z["zoom_histogram"].items()}

# hero
(HERE / "hero.html").write_text(head % """
.frame{width:1280px;height:640px;padding:64px 72px;display:grid;grid-template-columns:1.15fr 1fr;gap:48px;align-items:center}
h1{font:800 60px/1.04 Inter;letter-spacing:-.035em;margin:22px 0 20px}
h1 em{font-style:normal;background:linear-gradient(90deg,var(--haiku),var(--opus));-webkit-background-clip:text;color:transparent}
p.sub{font:400 21px/1.45 Inter;color:var(--text-secondary);max-width:540px}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px}
.stat{padding:0;overflow:hidden;position:relative}
.stat img{display:block;width:100%;height:300px;object-fit:cover}
.in{padding:22px 28px 24px}
.big{font:700 64px/1 'JetBrains Mono';letter-spacing:-.04em;margin:8px 0 8px}
.lbl{font:500 17px/1.4 Inter}.note{font:400 13px/1.5 Inter;color:var(--text-secondary);margin-top:6px}
.badge{position:absolute;top:16px;left:16px;font:600 12px 'JetBrains Mono';color:#0b0c0e;background:var(--haiku);padding:5px 9px;border-radius:6px}
""" + f"""<div class="frame"><div>
<div class="eyebrow">osm-pin-map · OpenStreetMap tiles → one PNG</div>
<h1>Numbered pins on a map,<br>zoom <em>picked for you</em>.</h1>
<p class="sub">One small Python module and CLI. Tile fetching follows the OSM tile policy: cache, throttle, own User-Agent, attribution.</p>
<div class="chips"><span class="chip"><span class="dot" style="background:var(--haiku)"></span>auto-zoom <small>{N:,} sets, 0 clipped</small></span>
<span class="chip"><span class="dot" style="background:var(--opus)"></span>cache <small>0 requests warm</small></span></div></div>
<div class="card stat"><span class="badge">MEASURED</span><img src="../lisbon_cafes.png">
<div class="in"><div class="eyebrow">Lisbon demo · 4 made-up pins · 800x600 · zoom {L['zoom']}</div>
<div class="big">{L['warm_median_s']*1000:.0f} ms</div><div class="lbl">warm-cache render, 0 tile requests</div>
<div class="note">cold: {L['first_run_s']} s for {L['tiles_downloaded']} tiles at a 1 s throttle</div></div></div></div></body></html>""")

# results: two maps
(HERE / "results.html").write_text(head % """
.frame{width:1280px;height:560px;padding:32px;display:grid;grid-template-columns:1fr 1fr;gap:24px}
.card{overflow:hidden}.card img{display:block;width:100%;height:400px;object-fit:cover}
.in{padding:14px 20px}.t{font:600 19px Inter}.s{font:400 14px Inter;color:var(--text-secondary);margin-top:4px}
""" + '<div class="frame">' + "".join(f"""<div class="card"><img src="../{n}.png"><div class="in"><div class="t">{t}</div><div class="s">{v['pins']} pins · auto zoom {v['zoom']} · {v['tiles_downloaded']} tiles downloaded, then {v['warm_median_s']*1000:.0f} ms warm</div></div></div>"""
                for n, t, v in (("lisbon_cafes", "Lisbon coffee stops (made-up)", L), ("kyoto_temples", "Kyoto temple walk (made-up)", K))) + "</div></body></html>")

def bars(rows, color, fmt, w=1280):
    mx = max(v for _, v, _ in rows)
    return "".join(f"""<div class="r"><span class="k">{k}</span><div class="tr"><div class="b" style="width:{v/mx*100:.1f}%;background:{c or color}"></div></div><b>{fmt(v)}</b></div>""" for k, v, c in rows)

fig_css = """.frame{width:1280px;height:560px;padding:40px 56px}.t{font:700 30px Inter;letter-spacing:-.02em;margin:14px 0 6px}
.s{font:400 16px Inter;color:var(--text-secondary);margin-bottom:22px}.r{display:grid;grid-template-columns:150px 1fr 120px;align-items:center;gap:16px;height:34px;font:500 15px 'JetBrains Mono'}
.tr{height:18px;background:var(--surface-2);border-radius:4px}.b{height:100%;border-radius:4px}.r b{font-weight:500;text-align:right}
.sim{position:absolute;top:36px;right:56px;font:600 12px 'JetBrains Mono';color:#0b0c0e;background:var(--fable);padding:5px 9px;border-radius:6px}"""
zr = [(f"zoom {z}", hist.get(z, 0), None) for z in range(7, 18)]
(HERE / "fig1.html").write_text(head % fig_css + f"""<div class="frame"><span class="sim">SIMULATED INPUT</span><div class="eyebrow">analysis/zoom_pick.py · offline</div><div class="t">Zoom the auto-picker chose, {N:,} random pin sets</div>
<div class="s">1-8 pins, 30 m to ~2 degrees wide, 4 canvas sizes. Every set fit with margin; the floor (zoom 3) was never hit.</div>{bars(zr, 'var(--haiku)', lambda v: f'{v:,}')}</div></body></html>""")
fr = [(f"fixed zoom {z}", fixed[z], "var(--sonnet)") for z in (14, 15, 16, 17)] + [("auto-zoom", 0, "var(--haiku)")]
(HERE / "fig2.html").write_text(head % fig_css.replace("height:34px", "height:64px") + f"""<div class="frame"><span class="sim">SIMULATED INPUT</span><div class="eyebrow">analysis/zoom_pick.py · offline</div><div class="t">Same {N:,} sets with one fixed zoom: pins cut off</div>
<div class="s">A set counts as cut off when any pin graphic crosses the canvas edge. Higher fixed zoom clips more: {pct(fixed[14])}% at 14, {pct(fixed[17])}% at 17. Auto-zoom: 0.</div>{bars(fr, 'var(--sonnet)', lambda v: f'{v:,} ({pct(v)}%)')}</div></body></html>""")
(HERE / "fig3.html").write_text(head % """.frame{width:1280px;height:560px;padding:40px 56px}.t{font:700 30px Inter;letter-spacing:-.02em;margin:14px 0 6px}.s{font:400 16px Inter;color:var(--text-secondary);margin-bottom:26px}
.g{display:grid;grid-template-columns:1fr 1fr;gap:20px}.c{padding:26px 30px}.n{font:700 44px 'JetBrains Mono';letter-spacing:-.03em;margin:10px 0 4px}.l{font:500 16px Inter;color:var(--text-secondary)}.h{font:600 18px Inter}
""" + f"""<div class="frame"><div class="eyebrow">analysis/render_bench.py · real tiles</div><div class="t">First run vs. cached run, 800x600, 4 pins</div>
<div class="s">Throttle 1 s between requests, one request at a time. Warm = median of {L['warm_runs']} runs, 0 requests.</div><div class="g">""" +
"".join(f"""<div class="card c"><div class="h">{t}</div><div class="n" style="color:var(--sonnet)">{v['first_run_s']} s</div><div class="l">cold · {v['tiles_downloaded']} tiles downloaded</div>
<div class="n" style="color:var(--haiku)">{v['warm_median_s']*1000:.0f} ms</div><div class="l">warm · 0 tiles downloaded</div></div>""" for t, v in (("Lisbon", L), ("Kyoto", K))) + "</div></div></body></html>")
(HERE / "fig4.html").write_text(head % fig_css.replace(".r{", ".r{display:none}.q{") + """<div class="frame"><div class="eyebrow">osm_pin_map/__init__.py · covered by tests</div><div class="t">What the tile-policy guard does for you</div>
<div class="s">All are defaults you can change, except that the attribution line cannot be empty.</div>
<div style="display:grid;gap:12px;font:500 18px Inter">""" + "".join(f"""<div class="card" style="padding:14px 20px;display:flex;justify-content:space-between"><span>{a}</span><span class="mono" style="color:var(--text-secondary);font-size:15px">{b}</span></div>"""
    for a, b in (("Identifying User-Agent on every request", "your own via --user-agent"), ("On-disk tile cache, reused for 7 days", "--cache-dir"), ("1 s between requests, one at a time (default)", "--min-interval"),
                 ("Refuses maps needing more than 48 new tiles, before the first request", "--max-new-tiles"), ("Attribution line always drawn", "text only, never empty"), ("Other tile servers", "--tile-url"))) + "</div></div></body></html>")

# flow.gif: auto-zoom walk-down for the Lisbon pins
pins = read_pins(ROOT / "examples/lisbon_cafes.pins")
size = (800, 600)
steps = []
for z in range(m.MAX_ZOOM, 2, -1):
    xs, ys = zip(*(m.world_px(a, b, z) for a, b in pins))
    steps.append((z, round(max(xs) - min(xs)), round(max(ys) - min(ys))))
    if steps[-1][1] <= size[0] - 2 * m.MARGIN and steps[-1][2] <= size[1] - 2 * m.MARGIN:
        break
(HERE / "flow.html").write_text(head % """.frame{width:960px;height:540px;padding:36px 44px}.t{font:700 28px Inter;letter-spacing:-.02em;margin:12px 0 4px}.s{font:400 15px Inter;color:var(--text-secondary)}
#cv{overflow:hidden;position:absolute;left:44px;top:120px;width:520px;height:390px}.cv{position:absolute;inset:0;border:2px solid var(--line);border-radius:10px;background:var(--surface-1)}
.ok{position:absolute;border:2px dashed var(--text-tertiary);left:11.25%;top:15%;right:11.25%;bottom:15%;border-radius:6px}
#bb{position:absolute;border:3px solid var(--sonnet);border-radius:6px;background:rgba(231,102,36,.12);transition:none}
#info{position:absolute;left:610px;top:130px;width:310px;font:500 17px/1.7 'JetBrains Mono'}#info b{font-weight:700}
""" + f"""<div class="frame"><div class="eyebrow">fit_zoom(pins, size) · real numbers, Lisbon demo pins</div><div class="t">Zoom in until the pins no longer fit</div>
<div class="s">Free area = canvas minus 90 px margin on every side (dashed). Largest zoom that fits wins.</div>
<div id="cv"><div class="cv"></div><div class="ok"></div><div id="bb"></div></div><div id="info"></div></div>
<script>const S={json.dumps(steps)},W=800,H=600,M=90;
function render(t){{const i=Math.min(S.length-1,Math.floor(t/1.5));const [z,w,h]=S[i];const fit=w<=W-2*M&&h<=H-2*M;
const k=520/W,bb=document.getElementById('bb');const bw=w*k,bh=h*k;bb.style.width=bw+'px';bb.style.height=bh+'px';bb.style.left=(260-bw/2)+'px';bb.style.top=(195-bh/2)+'px';
bb.style.borderColor=fit?'#00a888':'#e76624';bb.style.background=fit?'rgba(0,168,136,.16)':'rgba(231,102,36,.12)';
document.getElementById('info').innerHTML=`zoom <b>${{z}}</b><br>pin span ${{w}} x ${{h}} px<br>free area ${{W-2*M}} x ${{H-2*M}} px<br>`+(fit?'<b style="color:#00a888">fits: pick zoom '+z+'</b>':'<b style="color:#e76624">too big, zoom out</b>');}}
render(0);</script></body></html>""")

# terminal.gif: real captured output
out = [l.replace("analysis\\out\\", "") for l in cap if not l.startswith("real")]
reals = [l.split("\t")[1] for l in cap if l.startswith("real")]
cmd = "python -m osm_pin_map lisbon.png --pins-file examples/lisbon_cafes.pins --size 800x600"
(HERE / "terminal.html").write_text((head % """.frame{width:960px;height:600px;padding:28px}.win{height:100%;display:flex;flex-direction:column;overflow:hidden}
.bar{height:38px;display:flex;align-items:center;gap:8px;padding:0 14px;border-bottom:1px solid var(--line)}.bar i{width:12px;height:12px;border-radius:50%;background:#3a3a3a}
.bar span{margin-left:10px;font:500 12px 'JetBrains Mono';color:var(--text-tertiary)}pre{flex:1;padding:18px 20px;font:400 15px/1.7 'JetBrains Mono';color:#cfcfcf;white-space:pre;overflow:hidden}
.p{color:var(--haiku)}.c{color:var(--text-primary)}.d{color:var(--text-tertiary)}.cur{display:inline-block;width:8px;height:17px;background:#cfcfcf;vertical-align:-3px}""") +
f"""<div class="frame"><div class="card win"><div class="bar"><i></i><i></i><i></i><span>~ - bash (first run, then second run; real output)</span></div><pre id="t"></pre></div></div>
<script>const L=[["cmd",{json.dumps(cmd)}],["out",{json.dumps(out[0])}+"\\n<span class='d'>real {reals[0]}   (12 tiles, 1 s apart, includes Python start-up)</span>"],["cmd",{json.dumps(cmd)}],["out",{json.dumps(out[1])}+"\\n<span class='d'>real {reals[1]}</span>"]];
const CPS=60,plan=[];let t0=0.5;for(const [k,s] of L){{if(k=="cmd"){{plan.push([k,s,t0]);t0+=s.length/CPS+0.4;}}else{{plan.push([k,s,t0]);t0+=1.6;}}}}
const esc=x=>x.replace(/&/g,"&amp;").replace(/</g,"&lt;");
function render(t){{let h="",ty=false;for(const [k,s,a] of plan){{if(t<a)break;if(k=="cmd"){{const n=Math.min(s.length,Math.floor((t-a)*CPS));h+=`<span class='p'>$</span> <span class='c'>${{esc(s.slice(0,n))}}</span>`;if(n<s.length){{ty=true;break;}}h+="\\n";}}else h+=s.replace(/</g,'<')+"\\n";}}
if(!ty)h+=`<span class='p'>$</span> `;h+=`<span class="cur" style="opacity:${{ty||Math.floor(t*2)%2==0?1:0}}"></span>`;document.getElementById('t').innerHTML=h;}}
render(0);</script></body></html>""")
print("ok", steps[-1])
