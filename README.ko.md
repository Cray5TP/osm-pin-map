<p align="center"><img src="assets/hero.ko.png" alt="osm-pin-map: OpenStreetMap 지도에 번호 핀, 줌은 알아서. 캐시 렌더 20 ms, 타일 요청 0건" width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-15_passing-00a888?style=flat-square" alt="테스트 15개 통과">
  <img src="https://img.shields.io/badge/OSM_tile_policy-built_in-e76624?style=flat-square" alt="OSM 타일 정책 내장">
</p>

<h1 align="center">🗺️ 무작위 핀 10,000세트 중 잘린 핀 0개.<br>캐시가 있으면 20 ms, 요청 0건.</h1>

<h3 align="center">OpenStreetMap 타일로 번호 핀이 달린 PNG 한 장을 만들어 주는 작은 파이썬 모듈이에요. 줌은 알아서 고르고, 출처 표기는 항상 그려요.<br>가짜 핀 10,000세트(오프라인)와 실제 타일 24장(예의 바르게 받음)으로 쟀어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>✅ 10,000 / 10,000</h2><b>세트가 여백까지 안전하게 들어와요</b><br><sub>줌 15 고정이면 42%에서 핀이 잘려요</sub></td>
<td align="center" width="33%"><h2>⚡ 20 ms</h2><b>타일 캐시에서 그리는 시간</b><br><sub>처음엔 타일 12장, 1초 간격이라 11.5초</sub></td>
<td align="center" width="33%"><h2>🛡️ 48장</h2><b>지도 한 장당 새 타일 상한</b><br><sub>첫 요청 전에 거절해요. 대량 받기 없음</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#%EF%B8%8F-한계">⚠️ 한계</a> · <a href="README.md">🇬🇧 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="데모 지도 두 장: 리스본 카페(가상), 교토 사찰 산책(가상)" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="줌 17에서 시작해 핀 범위가 캔버스에서 여백을 뺀 영역에 들어올 때까지 줌을 낮춰요" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="전후 비교" width="100%"></p>

왼쪽은 `examples/lisbon_cafes.pins`의 가상 좌표 4개예요. 오른쪽은 `python -m osm_pin_map`이 이 좌표로 그린 지도 이미지예요(OpenStreetMap 타일, 출처 표기 포함). `python analysis/before_after.py`로 다시 만들어요.

## 🤔 왜 만들었나요

정적 지도 도구는 API 키가 필요하거나, 공개 타일 서버를 마구 두드리는 경우가 많아요. 이 도구는 둘 다 안 해요. 지도에 필요한 타일 10~20장만 하나씩 받아서 디스크에 기억해 두고, 작은 상한을 넘으면 멈춰요. `위도,경도`만 주면 되고, 핀 번호는 적은 순서예요.

| 하고 싶은 일 | 명령 |
|---|---|
| 번호 핀 지도, 줌은 자동 | `python -m osm_pin_map out.png --pins-file places.pins` |
| 다른 타일 서버 | `--tile-url "https://tiles.example.org/{z}/{x}/{y}.png"` |
| 내 User-Agent | `--user-agent "my-app/1.0 (me@example.org)"` 또는 환경변수 `OSM_PIN_MAP_UA` |
| 캐시 폴더 지정 | `--cache-dir PATH` (기본값: 사용자 캐시 폴더) |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="첫 실행은 타일 12장을 15초에 받고, 두 번째 실행은 캐시에서 0.6초에 읽어요" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/osm-pin-map
cd osm-pin-map
pip install .            # requests, Pillow >= 10.1, platformdirs 필요
osm-pin-map lisbon.png --pins-file examples/lisbon_cafes.pins --size 800x600
```

라이브러리로도 쓸 수 있어요.

```python
import osm_pin_map as m

src = m.TileSource(user_agent="my-app/1.0 (me@example.org)")   # 캐시와 속도 제한이 여기 있어요
m.render([(38.7110, -9.1395), (38.7139, -9.1334)], (800, 600), tiles=src).save("map.png")
print(src.fetched, src.cached)                                   # 새로 받은 타일 / 캐시에서 읽은 타일
```

## 📊 결과

모두 2026-12-14에 Windows PC 한 대(AMD Ryzen, Python 3.12.8, Pillow 13.0.0)에서 돌렸어요. 원본 수치는 [analysis/zoom_pick.json](analysis/zoom_pick.json), [analysis/render_bench.json](analysis/render_bench.json)에 있어요.

<table>
<tr>
<td width="50%"><img src="assets/fig1.ko.png" alt="가상 핀 10,000세트에서 고른 줌"><br><sub><b>그림 1</b> 가상 핀 10,000세트의 자동 줌. 4,304세트는 최대 줌 17, 나머지는 7~16에 퍼졌어요.</sub></td>
<td width="50%"><img src="assets/fig2.ko.png" alt="고정 줌에서 잘리는 세트 비율"><br><sub><b>그림 2</b> 같은 세트에 줌을 고정하면 35%(줌 14)~56%(줌 17)에서 핀이 잘려요. 자동 줌은 0.</sub></td>
</tr>
<tr>
<td width="50%"><img src="assets/fig3.ko.png" alt="처음 실행과 캐시 실행 시간"><br><sub><b>그림 3</b> 처음 실행 11.5초(타일 12장, 1초 간격), 캐시 실행 19~20 ms(7회 중앙값, 요청 0건).</sub></td>
<td width="50%"><img src="assets/fig4.ko.png" alt="타일 정책 보호 장치"><br><sub><b>그림 4</b> 정책 보호 장치: User-Agent, 캐시, 속도 제한, 타일 상한, 출처 표기, 사용자 서버.</sub></td>
</tr>
</table>

- **자동 줌 (가상 데이터, 오프라인, `python analysis/zoom_pick.py`)**: 무작위 핀 10,000세트, 시드 20261214, 핀 1~8개, 범위 약 30 m~2도, 캔버스 4종. 10,000세트 모두 핀 그림이 캔버스 안에 들어왔고, 핀과 가장자리 사이 최소 간격은 28 px(중앙값 128.5 px)였어요. 바닥 줌(3)에는 한 번도 닿지 않았어요. 한 번 고르는 데 약 0.014 ms 걸려요.
- **다운로드와 캐시 (실제 타일, `python analysis/render_bench.py`)**: 가상의 핀 4개짜리 800x600 지도 두 장, 각 타일 12장, 요청 간격 1초. 처음엔 지도당 11.5초, 캐시가 있으면 19~20 ms에 타일 0장이에요. 이 저장소를 만들며 요청한 타일은 모두 36장이에요(벤치 24장, 터미널 GIF 12장).

## ⚙️ 동작 방식

1. **줌.** `fit_zoom`이 핀을 Web-Mercator 픽셀로 바꿔서, 핀 범위가 `캔버스 - 2 x 90 px`에 들어오는 가장 큰 줌(최대 17)을 골라요. 순수 계산이라 네트워크를 쓰지 않아요.
2. **타일.** 화면에 타일이 대략 10~20장 필요해요. 7일이 안 된 캐시는 그대로 쓰고, 나머지는 내 User-Agent로 하나씩 1초 간격으로 받아요. 새로 받을 타일이 `--max-new-tiles`(48)를 넘으면 첫 요청 전에 멈춰요. 403·429는 바로 중단하고 재시도하지 않아요.
3. **그리기.** 타일을 붙이고 핀이 눈에 띄도록 색을 조금 누른 뒤, 번호 핀과 `© OpenStreetMap contributors` 띠를 그려요. 띠는 끌 수 없고, 문구는 바꿀 수 있어도 비울 수는 없어요.

### OSM 타일 사용 정책

`tile.openstreetmap.org`는 자원봉사자가 운영하고 [사용 정책](https://operations.osmfoundation.org/policies/tiles/)이 있어요. 이 도구는 기본값으로 정책을 따라요. 식별 가능한 User-Agent, 로컬 캐시, 낮은 요청 속도, 출처 표기, 대량 선받기 없음이에요. 지도 몇 장보다 많이 쓸 때는 직접 운영하는 타일 서버나 상용 제공자를 `--tile-url`로 지정하세요. `--min-interval 0`이나 아주 큰 `--max-new-tiles`도 가능하지만, 그러면 정책 준수는 사용자 책임이에요.

## ⚠️ 한계

- 한 서버의 래스터 타일을 256 px 원본 크기로 그려요. 최대 줌은 17이고 레티나(`@2x`)는 지원하지 않아요.
- 날짜변경선(경도 180도)에 걸친 핀은 `fit_zoom`이 처리하지 못해요(단순 경계 상자로 재요). 타일 이어붙이기는 `--zoom`을 직접 줄 때만 올바르게 그려져요.
- 핀 범위가 세계의 대부분이면 줌 3에서 잘려요.
- 캐시 20 ms는 파이썬 시작 시간을 뺀 값이에요. 터미널 GIF의 CLI 실행은 끝까지 0.57초 걸렸어요.
- 처음 실행 시간은 네트워크에 따라 달라요. 제 환경에서는 11.5초(라이브러리, 타일 12장), 15초(CLI, 같은 타일 12장, 시작 시간 포함)였어요.
- 자동 줌 수치는 무작위 가상 핀이라서, "고정 줌에서 잘리는 비율"은 제가 정한 범위에 따라 달라져요. "자동 줌은 0"은 그렇지 않아요.
- 경로선, 클러스터링, 번호 외 라벨은 없어요.

## 🛠️ 테스트

```sh
pip install -e .[test]
python -m pytest -q          # 오프라인 테스트 15개 (타일 다운로드는 가짜로 대체)
```

## ⭐ 도움이 됐다면

별을 눌러 주시면 다른 분들이 찾기 쉬워요. 지도 데이터는 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)예요. [CREDITS.md](CREDITS.md)를 봐 주세요.

## 📄 라이선스

코드는 MIT예요. 같이 들어 있는 Inter 글꼴은 SIL OFL 1.1이고, 지도 타일은 OpenStreetMap의 ODbL 데이터라 출처 표기를 지켜야 해요.
