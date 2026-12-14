import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sys, os

D = os.path.dirname(os.path.abspath(__file__))
SRC = '/root/.claude/uploads/2cd53b9a-4c9b-5175-8a15-8c2bfc2710af/814f50f9-image.jpg'
OUT = sys.argv[1] if len(sys.argv) > 1 else D
rng = np.random.default_rng(7)
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SANSB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

base0 = Image.open(SRC).convert('RGB').crop((0, 0, 1512, 1250))
W, H = base0.size

def top(x): return 352 + (x - 880) * 0.166      # topo da faixa (lado direito)
def bot(x): return 578 + (x - 850) * 0.118      # base da faixa

def poly_mask(pts, blur=1.2):
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m

def lum(a): return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]

def recolor(img, mask_l, sel, color, gamma=0.85, strength=1.0):
    a = np.asarray(img).astype(float)
    L = lum(a)
    m = (np.asarray(mask_l).astype(float) / 255.0) * sel
    ref = np.median(L[m > 0.5]) if (m > 0.5).any() else 128
    rel = np.clip(L / ref, 0.3, 1.6) ** gamma
    new = np.array(color, float)[None, None, :] * rel[..., None]
    out = a * (1 - m[..., None] * strength) + new * (m[..., None] * strength)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def coeffs(dst, src):
    A, B = [], []
    for (x, y), (X, Y) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); B.append(X)
        A.append([0, 0, 0, x, y, 1, -Y * x, -Y * y]); B.append(Y)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def warp_paste(img, layer, quad):
    """layer RGBA (w,h) -> quad [tl,tr,br,bl] no img"""
    w, h = layer.size
    c = coeffs(quad, [(0, 0), (w, 0), (w, h), (0, h)])
    t = layer.transform((W, H), Image.PERSPECTIVE, c, Image.BICUBIC)
    img.paste(t, (0, 0), t)
    return img

def wood(w, h, vertical=False, slat=18, gap=3, tone=(150, 92, 52), seed=1):
    r = np.random.default_rng(seed)
    if vertical:
        return np.transpose(wood(h, w, False, slat, gap, tone, seed), (1, 0, 2))
    n = r.random((h, max(2, w // 60)))
    g = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(float) / 255
    fine = r.random((h, max(2, w // 8)))
    f = np.asarray(Image.fromarray((fine * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(float) / 255
    shade = 0.82 + 0.22 * g + 0.10 * f
    rows = np.arange(h)
    k = rows // (slat + gap)
    tint = 0.88 + 0.22 * r.random(k.max() + 1)
    shade *= tint[k][:, None]
    pos = rows % (slat + gap)
    shade *= np.where(pos >= slat, 0.35, 1.0)[:, None]
    shade *= np.where(pos == 0, 1.12, 1.0)[:, None]
    shade *= np.where(pos == slat - 1, 0.8, 1.0)[:, None]
    a = np.array(tone, float)[None, None, :] * shade[..., None]
    return np.clip(a, 0, 255).astype(np.uint8)

def wood_img(w, h, **k): return Image.fromarray(wood(w, h, **k)).convert('RGBA')

# ---------- logo real ----------
LOGO = Image.open(os.path.join(D, 'logo_full.png')).convert('L')
MARK = LOGO.crop((230, 0, 420, 205))
MARK = MARK.crop(MARK.getbbox())
WORD = LOGO.crop((0, 235, LOGO.width, 315)); WORD = WORD.crop(WORD.getbbox())
SUB = LOGO.crop((0, 325, LOGO.width, 370)); SUB = SUB.crop(SUB.getbbox())

def metal(mask, kind='gold'):
    w, h = mask.size
    y = np.linspace(0, 1, h)[:, None]
    if kind == 'gold':
        c1, c2 = np.array([250, 222, 160.]), np.array([196, 150, 78.])
    elif kind == 'wood':
        c1, c2 = np.array([186, 120, 70.]), np.array([126, 74, 40.])
    elif kind == 'darkwood':
        c1, c2 = np.array([150, 96, 58.]), np.array([104, 62, 34.])
    else:
        c1, c2 = np.array([40, 40, 40.]), np.array([20, 20, 20.])
    col = c1 * (1 - y[..., None]) + c2 * y[..., None]
    col = np.repeat(col, w, axis=1)
    rgba = np.dstack([col, np.asarray(mask).astype(float)])
    return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA')

def sign_layer(kind='gold', H0=300, shadow=True):
    """logo | JUNKES / subtítulo, horizontal"""
    mk = MARK.resize((int(MARK.width * H0 / MARK.height), H0), Image.LANCZOS)
    wh = int(H0 * 0.36)
    wd = WORD.resize((int(WORD.width * wh / WORD.height), wh), Image.LANCZOS)
    sh = int(H0 * 0.11)
    sb = SUB.resize((int(SUB.width * sh / SUB.height), sh), Image.LANCZOS)
    tw = max(wd.width, sb.width)
    gap = int(H0 * 0.18)
    Wt = mk.width + gap * 2 + 6 + tw
    m = Image.new('L', (Wt, H0), 0)
    m.paste(mk, (0, 0))
    x = mk.width + gap
    ImageDraw.Draw(m).rectangle([x, int(H0 * 0.08), x + 5, int(H0 * 0.92)], fill=255)
    x += 6 + gap
    yw = int(H0 * 0.18)
    m.paste(wd, (x + (tw - wd.width) // 2, yw))
    m.paste(sb, (x + (tw - sb.width) // 2, yw + wh + int(H0 * 0.12)))
    m = m.filter(ImageFilter.MaxFilter(5))
    lay = Image.new('RGBA', (Wt + 20, H0 + 20), (0, 0, 0, 0))
    if shadow:
        s = Image.new('RGBA', m.size, (0, 0, 0, 150)); s.putalpha(m.point(lambda v: v * 0.55))
        lay.paste(s.filter(ImageFilter.GaussianBlur(4)), (10, 14), s.filter(ImageFilter.GaussianBlur(4)))
    g = metal(m, kind)
    lay.paste(g, (4, 4), g)
    return lay

def text_layer(lines, w, h, color=(225, 192, 125), size=22, font=SANS, spacing=1.35, shadow=True):
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    fonts = [ImageFont.truetype(fb, sz) for (_, sz, fb) in lines]
    tot = sum(int(f.size * spacing) for f in fonts)
    y = (h - tot) // 2
    for (t, sz, fb), f in zip(lines, fonts):
        tw = d.textlength(t, font=f)
        if shadow: d.text(((w - tw) / 2 + 1, y + 2), t, font=f, fill=(0, 0, 0, 120))
        d.text(((w - tw) / 2, y), t, font=f, fill=color + (255,))
        y += int(f.size * spacing)
    return lay

# ---------- etapas comuns ----------
def remove_old_sign(img):
    a = np.asarray(img).astype(float)
    pts = [(0, 205), (598, 296), (598, 512), (0, 440)]
    src = a.copy(); out = a.copy()
    for x in range(0, 600):
        k = x % 460
        xs = 606 + (k if k < 230 else 459 - k)
        dy = int(round((x - xs) * 0.165))
        col = np.roll(src[:, xs, :], dy, axis=0)
        out[:, x, :] = col
    mm = np.asarray(poly_mask(pts, 1.5)).astype(float)[..., None] / 255
    out = a * (1 - mm) + out * mm
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def _old_remove(img):
    a = np.asarray(img).astype(float)
    ref = a[400:520, 640:800].reshape(-1, 3)
    col = np.median(ref, axis=0)
    pts = [(0, 205), (598, 296), (598, 512), (0, 440)]
    m = poly_mask(pts, 1.5)
    fill = np.ones_like(a) * col[None, None, :]
    yy = np.arange(H)[:, None]
    fill *= (0.97 + 0.06 * ((yy - 200) / 320.0)).clip(0.9, 1.05)[..., None]
    fill += rng.normal(0, 4, a.shape)
    fill = np.asarray(Image.fromarray(np.clip(fill, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(float)
    mm = np.asarray(m).astype(float)[..., None] / 255
    out = a * (1 - mm) + fill * mm
    # sombra suave sob a laje
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def band_poly(x0=850, x1=1512):
    return [(x0, top(x0) - 2), (x1, top(x1) - 2), (x1, bot(x1)), (x0, bot(x0))]

def paint_band(img, color):
    a = np.asarray(img).astype(float)
    L = lum(a); sat = a.max(-1) - a.min(-1)
    sel = (L < 215).astype(float)
    return recolor(img, poly_mask(band_poly(), 1.0), sel, color, gamma=0.6)

def eave(x): return 98 + (x - 880) * 0.115

def paint_wall(img, color):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.polygon([(884, eave(884)), (1512, eave(1512)), (1512, top(1512) - 1), (884, top(884) - 1)], fill=255)
    d.polygon([(877, 219), (1011, 224), (1011, 366), (877, 362)], fill=0)
    d.polygon([(1071, 252), (1320, 296), (1320, 424), (1071, 395)], fill=0)
    d.polygon([(1355, 197), (1463, 204), (1463, 297), (1355, 293)], fill=0)
    d.polygon([(1362, 292), (1432, 296), (1432, 312), (1362, 309)], fill=0)
    d.line([(1150, 230), (1352, 258)], fill=0, width=9)
    m = m.filter(ImageFilter.GaussianBlur(1.0))
    a = np.asarray(img).astype(float)
    sel = np.ones(a.shape[:2])
    return recolor(img, m, sel, color, gamma=0.55)

def paint_door_wall(img, color):
    # parede branca em volta da porta (pequena), só se pedido
    a = np.asarray(img).astype(float)
    L = lum(a); sat = a.max(-1) - a.min(-1)
    sel = ((L > 170) & (sat < 30)).astype(float)
    pts = [(566, 632), (780, 632), (780, 1000), (566, 1000)]
    return recolor(img, poly_mask(pts, 1.0), sel, color, gamma=1.0)

DOOR_LEAF = [(588, 784), (719, 784), (719, 996), (588, 996)]
TRANSOM = [(588, 652), (719, 652), (719, 774), (588, 774)]

def car_mask():
    """protege o carro na frente da porta (tudo abaixo da linha do teto)"""
    a = np.asarray(base0).astype(float)
    m = np.zeros((H, W), bool)
    m[985:, :] = True
    return m

def paste_protect(img, newimg):
    a = np.asarray(img).copy(); b = np.asarray(newimg)
    keep = car_mask()
    b = b.copy(); b[keep] = a[keep]
    return Image.fromarray(b)

def door_wood(img, painted=None):
    w, h = 131, 212
    if painted:
        lay = Image.new('RGBA', (w, h), painted + (255,))
        d = ImageDraw.Draw(lay)
        for yy in (14, 112):
            d.rectangle([14, yy, w - 15, yy + 86], outline=tuple(int(c * 0.72) for c in painted) + (255,), width=3)
            d.line([16, yy + 2, w - 17, yy + 2], fill=tuple(min(255, int(c * 1.25)) for c in painted) + (255,), width=1)
    else:
        lay = wood_img(w, h, vertical=True, slat=11, gap=2, seed=3)
    d = ImageDraw.Draw(lay)
    # puxador latão vertical
    d.rectangle([w - 18, 50, w - 14, 175], fill=(205, 168, 98, 255))
    d.line([w - 18, 50, w - 18, 175], fill=(245, 215, 150, 255))
    new = img.copy()
    warp_paste(new, lay, DOOR_LEAF)
    return paste_protect(img, new)

def transom(img, dark_text=False, tone=(150, 92, 52)):
    w, h = 131, 122
    lay = wood_img(w, h, vertical=False, slat=9, gap=2, seed=5, tone=tone)
    col = (60, 34, 18) if dark_text else (232, 200, 135)
    t = text_layer([('Hemerson Henrique Junkes', 9, SANSB), ('OAB/PR 85.858', 8, SANS),
                    ('Charliena Vieira Junkes', 9, SANSB), ('OAB/PR 90.197', 8, SANS),
                    ('1º ANDAR', 9, SANSB)], w, h, color=col, shadow=not dark_text, spacing=1.45)
    lay.paste(t, (0, 0), t)
    return warp_paste(img, lay, TRANSOM)

def frame_wood(img):
    # moldura/portal de madeira em volta da porta
    new = img.copy()
    pieces = [((579, 640), (732, 640), (732, 652), (579, 652)),
              ((579, 640), (588, 640), (588, 996), (579, 996)),
              ((719, 640), (732, 640), (732, 996), (719, 996))]
    for q in pieces:
        x0, y0 = q[0]; x1, y1 = q[2]
        lay = wood_img(x1 - x0, y1 - y0, vertical=(y1 - y0) > (x1 - x0), slat=60, gap=0, seed=9)
        warp_paste(new, lay, list(q))
    return paste_protect(img, new)

def put_sign(img, kind, x0=1010, x1=1440, pad_t=0.22, pad_b=0.20, panel=None):
    tl = (x0, top(x0)); tr = (x1, top(x1)); br = (x1, bot(x1)); bl = (x0, bot(x0))
    if panel is not None:
        px0, px1 = x0 - 25, x1 + 25
        ptl = (px0, top(px0) + 30); ptr = (px1, top(px1) + 30)
        pbr = (px1, bot(px1) - 30); pbl = (px0, bot(px0) - 30)
        # sombra do painel
        sh = Image.new('RGBA', (100, 100), (0, 0, 0, 110))
        warp_paste(img, sh, [(ptl[0] + 6, ptl[1] + 8), (ptr[0] + 6, ptr[1] + 8), (pbr[0] + 6, pbr[1] + 8), (pbl[0] + 6, pbl[1] + 8)])
        pw = int(px1 - px0) * 2; ph = int((pbl[1] - ptl[1])) * 2
        warp_paste(img, wood_img(pw, ph, slat=26, gap=5, seed=11, tone=(112, 66, 36)), [ptl, ptr, pbr, pbl])
    lay = sign_layer(kind, H0=300)
    # caixa de texto dentro da faixa com margens
    def lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    qtl = lerp(tl, bl, pad_t); qbl = lerp(tl, bl, 1 - pad_b)
    qtr = lerp(tr, br, pad_t); qbr = lerp(tr, br, 1 - pad_b)
    # manter proporção: ajustar largura
    hh = qbl[1] - qtl[1]
    ww = hh * lay.width / lay.height
    cx = (x0 + x1) / 2
    xa, xb = cx - ww / 2, cx + ww / 2
    def yt(x): return qtl[1] + (qtr[1] - qtl[1]) * (x - x0) / (x1 - x0)
    def yb(x): return qbl[1] + (qbr[1] - qbl[1]) * (x - x0) / (x1 - x0)
    return warp_paste(img, lay, [(xa, yt(xa)), (xb, yt(xb)), (xb, yb(xb)), (xa, yb(xa))])

def spotlights(img, xs, color=(25, 25, 25)):
    d = ImageDraw.Draw(img, 'RGBA')
    for x in xs:
        y = top(x) + 10
        d.rectangle([x - 4, y - 3, x + 4, y + 5], fill=color + (255,))
        d.line([x, y, x + 26, y - 14], fill=color + (255,), width=3)
        d.polygon([(x + 20, y - 22), (x + 38, y - 12), (x + 32, y - 2), (x + 16, y - 12)], fill=color + (255,))
    # brilho
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for x in xs:
        y = top(x) + 14
        g.ellipse([x - 60, y, x + 120, y + 170], fill=(255, 225, 160, 38))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(35))) if img.mode == 'RGBA' else None
    return img

def glow_add(img, xs):
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for x in xs:
        y = top(x) + 10
        g.ellipse([x - 50, y, x + 110, y + 160], fill=(255, 222, 160, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(30))
    base = img.convert('RGBA'); base.alpha_composite(glow)
    return base.convert('RGB')

def gooseneck(img, xs):
    d = ImageDraw.Draw(img, 'RGBA')
    for x in xs:
        y = top(x) + 24
        d.line([x, y + 30, x, y], fill=(20, 20, 20, 255), width=4)
        d.arc([x, y - 22, x + 44, y + 22], 180, 270, fill=(20, 20, 20, 255), width=4)
        d.polygon([(x + 30, y - 6), (x + 58, y - 6), (x + 66, y + 10), (x + 22, y + 10)], fill=(20, 20, 20, 255))
    return glow_add(img, [x + 20 for x in xs])

def totem(img):
    x0, x1 = 728, 774; y0, y1 = 690, 985
    lay = wood_img((x1 - x0) * 3, (y1 - y0) * 3, vertical=True, slat=18, gap=4, seed=13)
    mk = metal(MARK.resize((int((x1 - x0) * 3 * 0.62), int((x1 - x0) * 3 * 0.62 * MARK.height / MARK.width)), Image.LANCZOS), 'gold')
    lay.paste(mk, ((lay.width - mk.width) // 2, 40), mk)
    # JUNKES vertical
    wd = WORD.rotate(90, expand=True)
    sc = (lay.width * 0.42) / wd.width
    wd = wd.resize((int(wd.width * sc), int(wd.height * sc)), Image.LANCZOS)
    g = metal(wd, 'gold'); lay.paste(g, ((lay.width - g.width) // 2, 40 + mk.height + 40), g)
    t = text_layer([('H. H. Junkes', 13, SANSB), ('OAB/PR 85.858', 11, SANS), ('C. V. Junkes', 13, SANSB),
                    ('OAB/PR 90.197', 11, SANS), ('1º ANDAR', 14, SANSB)], lay.width, 220, spacing=1.4)
    lay.paste(t, (0, lay.height - 240), t)
    sh = Image.new('RGBA', (10, 10), (0, 0, 0, 110))
    warp_paste(img, sh, [(x0 + 4, y0 + 5), (x1 + 4, y0 + 5), (x1 + 4, y1), (x0 + 4, y1)])
    new = img.copy()
    warp_paste(new, lay, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    return paste_protect(img, new)

def finish(img, name, label):
    img = img.convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    f = ImageFont.truetype(SANSB, 30)
    d.rectangle([0, H - 56, W, H], fill=(15, 20, 30, 190))
    d.text((24, H - 46), label, font=f, fill=(240, 230, 210, 255))
    img.save(os.path.join(OUT, name), quality=90)

# ---------- versões ----------
def versao_A():
    im = remove_old_sign(base0.copy())
    im = paint_wall(im, (40, 52, 78))
    im = paint_band(im, (30, 40, 62))
    im = im.convert('RGBA')
    im = put_sign(im, 'gold', x0=1060, x1=1400, pad_t=0.34, pad_b=0.32, panel=True)
    im = im.convert('RGB')
    im = door_wood(im); im = transom(im)
    im = glow_add(im, [1060, 1330])
    im = spotlights(im.convert('RGBA'), [1040, 1310]).convert('RGB')
    finish(im, 'enxuta-A-marinho-painel-madeira.jpg', 'Versão enxuta A — marinho + painel de madeira')

def versao_B():
    im = remove_old_sign(base0.copy())
    im = paint_wall(im, (98, 114, 94))
    im = paint_band(im, (228, 222, 206))
    im = im.convert('RGBA')
    im = put_sign(im, 'darkwood', x0=1030, x1=1420, pad_t=0.27, pad_b=0.25)
    im = im.convert('RGB')
    im = door_wood(im); im = transom(im, dark_text=True, tone=(170, 112, 66))
    im = glow_add(im, [1060, 1330])
    im = spotlights(im.convert('RGBA'), [1040, 1310]).convert('RGB')
    finish(im, 'enxuta-B-salvia-letras-madeira.jpg', 'Versão enxuta B — sálvia + letras de madeira')

def versao_C():
    im = remove_old_sign(base0.copy())
    im = paint_band(im, (58, 60, 64))
    im = im.convert('RGBA')
    im = put_sign(im, 'gold', x0=1030, x1=1420, pad_t=0.27, pad_b=0.25)
    im = im.convert('RGB')
    im = door_wood(im); im = transom(im)
    im = totem(im)
    finish(im, 'enxuta-C-minima-grafite-totem.jpg', 'Versão enxuta C — mínima: faixa grafite + totem')

def versao_D():
    im = remove_old_sign(base0.copy())
    im = paint_wall(im, (196, 182, 152))
    im = paint_band(im, (34, 66, 52))
    im = im.convert('RGBA')
    im = put_sign(im, 'gold', x0=1030, x1=1420, pad_t=0.30, pad_b=0.26)
    im = im.convert('RGB')
    im = frame_wood(im)
    im = door_wood(im, painted=(36, 70, 55)); im = transom(im)
    im = gooseneck(im, [1050, 1340])
    finish(im, 'enxuta-D-creme-verde-moldura.jpg', 'Versão enxuta D — creme + faixa verde + moldura')

for f in sys.argv[2:] or ['A', 'B', 'C', 'D']:
    globals()['versao_' + f]()
print('ok')
