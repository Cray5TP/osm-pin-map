import io
import os
import random
import time

import pytest
from PIL import Image

import osm_pin_map as m
from osm_pin_map.__main__ import main, read_pins


class FakeSource(m.TileSource):
    """Never touches the network: returns a grey tile and records the requested URLs."""

    def __init__(self, tmp_path, **kw):
        super().__init__(cache_dir=tmp_path, min_interval=0, **kw)
        self.urls = []

    def _download(self, url):
        self.urls.append(url)
        buf = io.BytesIO()
        Image.new("RGB", (256, 256), (200, 220, 200)).save(buf, "PNG")
        return buf.getvalue()


LISBON = [(38.7110, -9.1395), (38.7139, -9.1334), (38.7075, -9.1365)]


def test_world_px_known_points():
    assert m.world_px(0, 0, 0) == (128, 128)
    x, y = m.world_px(0, -180, 1)
    assert (x, round(y)) == (0, 256)


def test_fit_zoom_single_pin_is_max():
    assert m.fit_zoom([(10, 10)], (1000, 760)) == m.MAX_ZOOM


def test_fit_zoom_random_sets_keep_pins_inside_margin():
    rng = random.Random(1)
    size = (1000, 760)
    for _ in range(300):
        lat, lon, span = rng.uniform(-60, 60), rng.uniform(-170, 170), 10 ** rng.uniform(-4, 0.5)
        pins = [(lat + rng.uniform(0, span), lon + rng.uniform(0, span)) for _ in range(rng.randint(2, 8))]
        z = m.fit_zoom(pins, size)
        xs, ys = zip(*(m.world_px(a, b, z) for a, b in pins))
        if z > 3:  # zoom 3 is the floor and may clip
            assert max(xs) - min(xs) <= size[0] - 2 * m.MARGIN
            assert max(ys) - min(ys) <= size[1] - 2 * m.MARGIN
            if z < m.MAX_ZOOM:  # and one zoom more would not fit
                xs, ys = zip(*(m.world_px(a, b, z + 1) for a, b in pins))
                assert max(xs) - min(xs) > size[0] - 2 * m.MARGIN or max(ys) - min(ys) > size[1] - 2 * m.MARGIN


@pytest.mark.parametrize("bad", [[], [(91, 0)], [(0, 181)]])
def test_bad_pins_rejected(bad):
    with pytest.raises(ValueError):
        m.fit_zoom(bad, (100, 100))


def test_render_draws_pins_and_attribution_and_uses_ua(tmp_path):
    src = FakeSource(tmp_path)
    img = m.render(LISBON, (600, 400), tiles=src)
    assert img.size == (600, 400)
    assert src.fetched == len(src.urls) > 0
    assert all(u.startswith("https://tile.openstreetmap.org/") for u in src.urls)
    assert src.user_agent == m.USER_AGENT
    # attribution box is the white strip in the bottom-right corner; pin colour is present
    assert img.getpixel((595, 395))[0] > 200 and img.getpixel((595, 395))[2] > 200
    assert m.PIN_COLOR in {c for _, c in img.getcolors(1_000_000)}


def test_attribution_cannot_be_empty(tmp_path):
    with pytest.raises(ValueError):
        m.render(LISBON, (300, 300), tiles=FakeSource(tmp_path), attribution="  ")


def test_second_render_uses_cache_only(tmp_path):
    first = FakeSource(tmp_path)
    m.render(LISBON, (600, 400), tiles=first)
    second = FakeSource(tmp_path)
    m.render(LISBON, (600, 400), tiles=second)
    assert second.urls == [] and second.fetched == 0 and second.cached == first.fetched


def test_stale_cache_is_refetched(tmp_path):
    src = FakeSource(tmp_path, max_age=60)
    m.render(LISBON, (300, 300), tiles=src)
    for p in src.dir.iterdir():
        os.utime(p, (time.time() - 3600,) * 2)
    again = FakeSource(tmp_path, max_age=60)
    m.render(LISBON, (300, 300), tiles=again)
    assert again.fetched == src.fetched


def test_tile_cap_refuses_before_any_request(tmp_path):
    src = FakeSource(tmp_path, max_new_tiles=2)
    with pytest.raises(m.TooManyTiles):
        m.render(LISBON, (1000, 760), tiles=src)
    assert src.urls == []


def test_custom_server_gets_own_cache_dir_and_ua(tmp_path):
    a = FakeSource(tmp_path)
    b = FakeSource(tmp_path, url="https://tiles.example.org/{z}/{x}/{y}.png", user_agent="my-app/2 (me@example.org)")
    assert a.dir != b.dir
    m.render(LISBON, (300, 300), tiles=b)
    assert b.urls[0].startswith("https://tiles.example.org/") and b.user_agent == "my-app/2 (me@example.org)"


def test_throttle_spaces_requests(monkeypatch, tmp_path):
    sleeps = []
    monkeypatch.setattr(time, "sleep", sleeps.append)

    class R:
        content = b""

        def raise_for_status(self):
            pass

    monkeypatch.setattr(m.requests, "get", lambda *a, **k: R())
    src = m.TileSource(cache_dir=tmp_path, min_interval=1.0)
    src._download("u")
    src._download("u")
    assert len(sleeps) == 1 and 0 < sleeps[0] <= 1.0


def test_date_line_wrap_renders(tmp_path):
    img = m.render([(0.0, 179.9999), (0.0, -179.9999)], (400, 300), zoom=3, tiles=FakeSource(tmp_path))
    assert img.size == (400, 300)


def test_cli_pins_file_and_output(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(m.TileSource, "_download", FakeSource._download, raising=True)
    monkeypatch.setattr(m.TileSource, "urls", [], raising=False)
    f = tmp_path / "p.pins"
    f.write_text("# c\n38.71,-9.14  # one\n38.72,-9.13\n")
    assert read_pins(f) == [(38.71, -9.14), (38.72, -9.13)]
    out = tmp_path / "o.png"
    main([str(out), "--pins-file", str(f), "--size", "400x300", "--cache-dir", str(tmp_path / "c"), "--min-interval", "0"])
    assert Image.open(out).size == (400, 300)
    assert "downloaded" in capsys.readouterr().out
