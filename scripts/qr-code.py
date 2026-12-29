"""Erzeugt den QR-Code zu tomshuetteborkum.de als SVG und als gestaltete Karte (HTML für den Druck)."""
from pathlib import Path
import cv2

URL = 'https://tomshuetteborkum.de/'
OUT = Path(__file__).resolve().parent.parent / 'qr-code'
INK = '#0a2f3b'

params = cv2.QRCodeEncoder_Params()
params.correction_level = cv2.QRCodeEncoder_CORRECT_LEVEL_H  # 30 % dürfen verdeckt oder beschädigt sein
grid = cv2.QRCodeEncoder_create(params).encode(URL)
ys, xs = (grid == 0).nonzero()
grid = grid[ys.min():ys.max() + 1, xs.min():xs.max() + 1] == 0
n = len(grid)
q = 4  # vorgeschriebener heller Rand
size = n + 2 * q
logo = 7
a, b = (n - logo) // 2, (n + logo) // 2


def finder(y, x):
    return (y < 7 and x < 7) or (y < 7 and x >= n - 7) or (y >= n - 7 and x < 7)


path = ''.join(f'M{x + q} {y + q}h1v1h-1z' for y in range(n) for x in range(n)
               if grid[y][x] and not finder(y, x) and not (a <= y < b and a <= x < b))
# Eckmarken bewusst genormt eckig: Mit abgerundeten Ecken scheiterten die Lesetests
eyes = ''.join(
    f'<rect x="{x + q + .5}" y="{y + q + .5}" width="6" height="6" fill="none" stroke="{INK}" shape-rendering="crispEdges"/>'
    f'<rect x="{x + q + 2}" y="{y + q + 2}" width="3" height="3" fill="{INK}"/>'
    for y, x in ((0, 0), (0, n - 7), (n - 7, 0)))
c = size / 2
ring = (f'<g transform="translate({c - 3} {c - 3}) scale({6 / 64})"><circle cx="32" cy="32" r="22" fill="none" stroke="#fff" stroke-width="16"/>'
        '<circle cx="32" cy="32" r="22" fill="none" stroke="#1f6fbf" stroke-width="16" stroke-dasharray="17.28 17.28" transform="rotate(-22.5 32 32)"/>'
        f'<circle cx="32" cy="32" r="30" fill="none" stroke="{INK}" stroke-width="2.5"/><circle cx="32" cy="32" r="14" fill="none" stroke="{INK}" stroke-width="2.5"/></g>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}"><title>QR-Code zu {URL}</title>'
       f'<rect width="{size}" height="{size}" fill="#fff"/><path d="{path}" fill="{INK}" shape-rendering="crispEdges"/>{eyes}{ring}</svg>')
(OUT / 'qr-toms-huette.svg').write_text(svg, encoding='utf-8')

(OUT / 'karte.html').write_text(f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><title>QR-Karte Toms Hütte</title><style>
@page{{size:105mm 148mm;margin:0}}*{{box-sizing:border-box;margin:0}}
html{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{width:105mm;height:148mm;position:relative;overflow:hidden;background:#fff;color:{INK};text-align:center;font-family:"Segoe UI",sans-serif}}
.top{{position:absolute;inset:0 0 auto;height:56mm;background:linear-gradient(rgba(10,47,59,.34),rgba(10,47,59,.12)),url(../images/duenen.webp) 50% 47%/112%}}
.top svg{{position:absolute;left:0;bottom:-.3mm;width:100%;height:13mm}}
.brand{{position:absolute;left:0;right:0;top:7mm;color:#fff;font:700 11mm/1 "Palatino Linotype",Georgia,serif;text-shadow:0 .4mm 2mm rgba(0,30,45,.55)}}
.brand small{{display:block;margin-top:2.2mm;font:700 4.5mm/1.2 "Segoe UI",sans-serif}}
.qr{{position:absolute;left:21.5mm;top:33mm;width:62mm;height:62mm;padding:1.5mm;background:#fff;border-radius:5mm;box-shadow:0 2mm 7mm rgba(10,47,59,.28)}}
.qr img{{display:block;width:100%;height:100%}}
h1{{position:absolute;left:0;right:0;top:101mm;font:700 9mm/1.1 "Palatino Linotype",Georgia,serif}}
p{{position:absolute;left:0;right:0;top:113.5mm;font-size:4.6mm;font-weight:600;color:#15586b}}
.url{{position:absolute;left:50%;top:123.5mm;transform:translateX(-50%);background:#1f6fbf;color:#fff;font-weight:700;font-size:5.4mm;line-height:1;padding:2.6mm 6mm 3.1mm;border-radius:9mm;white-space:nowrap}}
.stripe{{position:absolute;left:0;right:0;bottom:0;height:3.5mm;background:repeating-linear-gradient(90deg,#8ccbea 0 5mm,#fff 5mm 8.75mm)}}
</style></head><body><div class="top"><svg viewBox="0 0 1440 120" preserveAspectRatio="none"><path d="M0 62C240 112 480 14 720 46S1200 118 1440 70V120H0Z" fill="#8ccbea" opacity=".7"/><path d="M0 96C200 62 420 120 720 92S1240 106 1440 86V120H0Z" fill="#fff"/></svg></div>
<div class="brand">Toms Hütte<small>Ferienwohnung auf Borkum</small></div>
<div class="qr"><img src="qr-toms-huette.svg" alt=""></div>
<h1>Jetzt scannen</h1><p>Bilder, Preise und freie Termine</p><div class="url">tomshuetteborkum.de</div><div class="stripe"></div></body></html>''', encoding='utf-8')
print(f'{n} x {n} Felder, Logo verdeckt {logo * logo / n / n:.1%}')
