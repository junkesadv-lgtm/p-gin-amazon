"""Gera o caderno técnico de marcenaria (HTML -> PDF via Chromium).
Uso: python3 -I gerar_caderno.py <pasta_saida>"""
import sys, os, base64
OUT = sys.argv[1]
BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, '..', 'conceitos')
def b64(p):
    return 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()

INK = '#1d2a36'; ACC = '#3f5a3c'; DIM = '#1a4d8f'; RED = '#b3261e'

# ---------- helpers SVG (unidades em mm) ----------
def rect(x, y, w, h, fill='none', stroke=INK, sw=6, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def line(x1, y1, x2, y2, stroke=INK, sw=5, extra=''):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'
def text(x, y, s, size=55, fill=INK, anchor='middle', weight='400', extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" dominant-baseline="middle" {extra}>{s}</text>'
def dim_h(x1, x2, y, label, size=50, off=0):
    t = 18
    return (line(x1, y, x2, y, DIM, 4) + line(x1, y - t, x1, y + t, DIM, 5) + line(x2, y - t, x2, y + t, DIM, 5)
            + text((x1 + x2) / 2, y - 32 + off, label, size, DIM))
def dim_v(x, y1, y2, label, size=50, side=1):
    t = 18
    tx = x + side * 30
    return (line(x, y1, x, y2, DIM, 4) + line(x - t, y1, x + t, y1, DIM, 5) + line(x - t, y2, x + t, y2, DIM, 5)
            + text(tx, (y1 + y2) / 2, label, size, DIM, 'start' if side > 0 else 'end'))
def hatch(id_, color='#9fb59a', gap=40):
    return (f'<pattern id="{id_}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="{gap}" stroke="{color}" stroke-width="6"/></pattern>')

# ---------- PLANTA ----------
def planta():
    W, L = 1700, 2760
    s = [f'<svg viewBox="-560 -330 3000 3560" xmlns="http://www.w3.org/2000/svg" font-family="Inter, DejaVu Sans, sans-serif">',
         '<defs>' + hatch('h1') + hatch('h2', '#c9c9c9', 30) + '</defs>']
    t = 120
    s.append(rect(-t, -t, W + 2 * t, L + 2 * t, '#6b6b6b', 'none', 0))
    s.append(rect(0, 0, W, L, '#fff', 'none', 0))
    # parede irregular
    s.append(f'<path d="M{W},0 Q{W-25},{L*0.35} {W},{L*0.55} T{W},{L}" fill="none" stroke="{RED}" stroke-width="14" stroke-dasharray="40 25"/>')
    # janela + ar
    s.append(rect(400, -t, 900, t, '#d6e6f3', '#3b6ea5', 8))
    s.append(text(850, -215, 'JANELA (posição e largura a medir)', 52))
    s.append(rect(560, 12, 580, 90, 'none', '#666', 5, 'stroke-dasharray="25 15"'))
    s.append(text(850, 57, 'ar-condicionado (acima)', 40, '#666'))
    # porta
    s.append(rect(0, L, 750, t, '#fff', 'none', 0))
    s.append(line(0, L, 0, L - 750, '#8a5a2b', 22))
    s.append(f'<path d="M0,{L-750} A750,750 0 0 1 750,{L}" fill="none" stroke="#8a5a2b" stroke-width="5" stroke-dasharray="20 12"/>')
    s.append(text(560, L + 205, 'PORTA ≈ 0,75 (abre para a parede esquerda — confirmar)', 44))
    # aéreo opcional (projeção)
    s.append(rect(W - 330, 150, 330, 1140, 'url(#h2)', '#888', 5, 'stroke-dasharray="25 15"'))
    s.append(text(W - 165, 720, 'M3', 60, '#555', weight='700'))
    s.append(text(W - 165, 800, 'aéreo', 42, '#555')); s.append(text(W - 165, 850, '(opcional)', 42, '#555'))
    # mesa
    s.append(rect(590, 750, 1100, 550, '#e3c9a3', INK, 7))
    s.append(rect(1290, 760, 390, 530, '#cfae80', INK, 5))
    s.append(text(940, 1000, 'M2 — MESA', 58, INK, weight='700'))
    s.append(text(940, 1075, '1.100 × 550', 48))
    s.append(text(1485, 1025, 'gaveteiro', 40))
    s.append(f'<circle cx="1700" cy="770" r="0"/>')
    s.append(f'<circle cx="1620" cy="820" r="32" fill="#fff" stroke="{INK}" stroke-width="5"/>')
    # cadeira do profissional
    s.append(f'<circle cx="940" cy="390" r="300" fill="#4a4a4a"/>')
    s.append(text(940, 390, 'profissional', 44, '#fff'))
    # cadeiras clientes
    for x in (140, 760):
        s.append(rect(x, 1400, 500, 520, '#bdbdbd', INK, 5, 'rx="40"'))
        s.append(text(x + 250, 1660, 'cliente', 44))
    # armário M1
    s.append(rect(W - 330, 1310, 330, 1450, 'url(#h1)', ACC, 8))
    s.append(line(W - 330, 2035, W, 2035, ACC, 6))
    s.append(text(W - 165, 1670, 'M1', 60, ACC, weight='700'))
    s.append(text(W - 165, 2400, 'M1', 60, ACC, weight='700'))
    # passagem
    s.append(rect(20, 760, 550, 530, 'none', RED, 6, 'stroke-dasharray="25 15"'))
    s.append(text(295, 990, 'passagem', 46, RED)); s.append(text(295, 1050, '≥ 580', 46, RED, weight='700'))
    # cotas
    x = W + 170
    s.append(dim_v(x, 0, 750, '750 profissional', 46))
    s.append(dim_v(x, 750, 1300, '550 mesa', 46))
    s.append(dim_v(x, 1300, 2010, '≈ 710 clientes', 46))
    s.append(dim_v(x, 2010, L, '≈ 750 giro porta', 46))
    s.append(dim_h(W - 330, W, 1250, '330', 44))
    s.append(dim_h(0, W, L + 330, 'LARGURA ≈ 1.700 (medir em 3 pontos e 3 alturas)', 50, 95))
    s.append(dim_v(-200, 1310, L, 'M1 ≈ 1.450', 46, side=-1))
    s.append(text(W - 30, -60 + 0, '', 10))
    s.append(f'<text x="{W+50}" y="{L*0.5}" font-size="46" fill="{RED}" transform="rotate(90 {W+50} {L*0.5})" text-anchor="middle">parede irregular — ver item 3</text>')
    s.append('</svg>')
    return ''.join(s)

# ---------- ELEVAÇÃO M1 ----------
def elev_m1():
    W, H = 1450, 2600
    col = W / 2
    s = [f'<svg viewBox="-560 -260 2540 3120" xmlns="http://www.w3.org/2000/svg" font-family="Inter, DejaVu Sans, sans-serif">',
         '<defs>' + hatch('h3', '#e5d8c3', 30) + '</defs>']
    s.append(line(-200, 0, W + 200, 0, '#888', 8))
    s.append(line(-200, H, W + 200, H, '#888', 8))
    s.append(text(-200, -40, 'teto (irregular)', 42, '#666', 'start'))
    s.append(text(-200, H + 50, 'piso', 42, '#666', 'start'))
    Y = lambda h: H - h
    for c in range(2):
        x0 = c * col
        # rodapé recuado
        s.append(rect(x0 + 40, Y(100), col - 80, 100, '#bbb', INK, 4))
        # corpo inferior: 100..1000, 2 portas
        for d in range(2):
            dx = x0 + 3 + d * (col / 2)
            s.append(rect(dx, Y(1000) + 2, col / 2 - 6, 896, '#f4f1ea', INK, 5))
        s.append(rect(x0 + col / 2 - 40, Y(1000) + 30, 80, 14, INK, 'none', 0))  # cava
        s.append(f'<circle cx="{x0 + col/2 + 45}" cy="{Y(1000)+90}" r="14" fill="none" stroke="{INK}" stroke-width="5"/>')
        # nicho 1000..1350
        s.append(rect(x0 + 3, Y(1350), col - 6, 350, 'url(#h3)', INK, 5))
        s.append(line(x0 + 30, Y(1350) + 18, x0 + col - 30, Y(1350) + 18, '#e0a100', 12))
        # portas superiores 1350..2550
        for d in range(2):
            dx = x0 + 3 + d * (col / 2)
            s.append(rect(dx, Y(2550) + 2, col / 2 - 6, 1196, '#f4f1ea', INK, 5))
        s.append(rect(x0 + col / 2 - 40, Y(1350) - 44, 80, 14, INK, 'none', 0))
        s.append(f'<circle cx="{x0 + col/2 + 45}" cy="{Y(1350)-100}" r="14" fill="none" stroke="{INK}" stroke-width="5"/>')
        # dobradiças (marcação)
        for d in range(2):
            hx = x0 + 3 + 25 if d == 0 else x0 + col - 3 - 25
            for hy in (Y(1350) - 120, Y(1950), Y(2550) + 120):
                s.append(rect(hx - 10, hy - 22, 20, 44, '#999', 'none', 0))
            for hy in (Y(1000) + 110, Y(100) - 110):
                s.append(rect(hx - 10, hy - 22, 20, 44, '#999', 'none', 0))
    # tira de ajuste no teto
    s.append(rect(0, 0, W, 50, '#f6d7d4', RED, 5))
    s.append(text(W / 2, 25, 'tira de ajuste recortada no teto (escribe)', 34, RED))
    s.append(text(W / 2, Y(1175), 'NICHO ABERTO + LED', 46, INK, weight='600'))
    s.append(text(col / 2, Y(550), 'C1', 70, ACC, weight='700'))
    s.append(text(col * 1.5, Y(550), 'C2', 70, ACC, weight='700'))
    # cotas verticais
    x = W + 90
    s.append(dim_v(x, Y(100), H, '100 rodapé', 42))
    s.append(dim_v(x, Y(1000), Y(100), '900 portas inf.', 42))
    s.append(dim_v(x, Y(1350), Y(1000), '350 nicho', 42))
    s.append(dim_v(x, Y(2550), Y(1350), '≈ 1.200 portas sup.', 42))
    s.append(dim_v(x, 0, Y(2550), '≈ 50', 42))
    s.append(dim_v(-120, 0, H, 'pé-direito ≈ 2.600', 44, side=-1))
    s.append(dim_h(0, col, H + 150, '≈ 725 (C1)', 44, 0))
    s.append(dim_h(col, W, H + 150, '≈ 725 (C2)', 44, 0))
    s.append(dim_h(0, W, H + 290, 'TOTAL ≈ 1.450 — ajustar à medição', 46, 0))
    s.append(text(0, -160, '← lado da mesa / janela', 44, '#555', 'start'))
    s.append(text(W, -160, 'lado da entrada →', 44, '#555', 'end'))
    s.append('</svg>')
    return ''.join(s)

# ---------- CORTE M1 ----------
def corte_m1():
    H = 2600; D = 330
    s = [f'<svg viewBox="-300 -200 1000 3000" xmlns="http://www.w3.org/2000/svg" font-family="Inter, DejaVu Sans, sans-serif">']
    Y = lambda h: H - h
    s.append(f'<path d="M0,0 Q-22,{H*0.4} 0,{H*0.6} T0,{H}" fill="none" stroke="{RED}" stroke-width="12" stroke-dasharray="30 18"/>')
    s.append(text(-40, -60, 'parede', 40, RED, 'end'))
    gap = 15
    x0 = gap
    # corpo inferior
    s.append(rect(x0, Y(1000), D - gap - 18, 900, '#f4f1ea', INK, 5))
    s.append(rect(D - 18, Y(1000), 18, 900, '#e5dccb', INK, 4))  # porta
    s.append(rect(x0 + 50, Y(100), D - gap - 18 - 50, 100, '#bbb', INK, 4))
    s.append(line(x0 + 20, Y(550), D - 25, Y(550), INK, 8))
    # superior com nicho
    s.append(rect(x0, Y(2550), D - gap - 18, 1550, '#f4f1ea', INK, 5))
    s.append(rect(D - 18, Y(2550), 18, 1200, '#e5dccb', INK, 4))
    s.append(line(x0, Y(1350), D - 18, Y(1350), INK, 8))
    s.append(line(x0 + 20, Y(1750), D - 25, Y(1750), INK, 8))
    s.append(line(x0 + 20, Y(2150), D - 25, Y(2150), INK, 8))
    s.append(line(x0 + 40, Y(1350) + 14, D - 40, Y(1350) + 14, '#e0a100', 12))
    s.append(rect(0, 0, D, 50, '#f6d7d4', RED, 4))
    # pasta AZ
    s.append(rect(x0 + 15, Y(1000) + 40, 285, 330, 'none', '#3b6ea5', 5, 'stroke-dasharray="18 10"'))
    s.append(text(x0 + 160, Y(1000) + 205, 'pasta AZ', 34, '#3b6ea5'))
    s.append(text(x0 + 160, Y(1000) + 250, '285', 34, '#3b6ea5'))
    s.append(dim_h(0, D, H + 110, '330 total', 42, 0))
    s.append(dim_h(0, gap, -130, '', 30))
    s.append(text(gap + 40, -130, 'folga ≥ 10–15', 34, DIM, 'start'))
    s.append(text(D + 30, Y(1175), 'nicho', 38, INK, 'start'))
    s.append(text(D + 30, Y(1950), 'portas', 38, INK, 'start'))
    s.append(text(D + 30, Y(550), 'portas', 38, INK, 'start'))
    s.append(text(D + 30, Y(50), 'rodapé', 38, INK, 'start'))
    s.append(text(D + 30, Y(50) + 45, 'recuado', 38, INK, 'start'))
    s.append('</svg>')
    return ''.join(s)

# ---------- MESA ----------
def mesa():
    s = [f'<svg viewBox="-200 -200 2700 1150" xmlns="http://www.w3.org/2000/svg" font-family="Inter, DejaVu Sans, sans-serif">']
    # vista frontal (lado do profissional)
    H = 750; W = 1100
    Y = lambda h: H - h
    s.append(line(-120, H, W + 120, H, '#888', 6))
    s.append(rect(0, Y(750), W, 25, '#cfae80', INK, 5))
    s.append(rect(0, Y(725), 25, 725, '#e3c9a3', INK, 5))
    s.append(rect(W - 400, Y(725), 400, 725, '#e3c9a3', INK, 5))
    for i, (a, b) in enumerate(((725, 575), (575, 400), (400, 20))):
        s.append(rect(W - 395, Y(a) + 4, 390, a - b - 8, '#f1e2c9', INK, 4))
        s.append(rect(W - 230, Y(a) + 20, 60, 10, INK, 'none', 0))
    s.append(f'<circle cx="{W-200}" cy="{Y(690)}" r="11" fill="none" stroke="{INK}" stroke-width="4"/>')
    s.append(rect(25, Y(725), W - 425, 350, 'none', '#888', 4, 'stroke-dasharray="20 12"'))
    s.append(text((25 + W - 400) / 2, Y(560), 'painel frontal (lado cliente)', 36, '#666'))
    s.append(text((W - 400) / 2, Y(200), 'vão para pernas ≈ 675', 40, DIM))
    s.append(dim_h(0, W, H + 90, '1.100', 44, 0))
    s.append(dim_v(-80, 0, H, '750', 44, side=-1))
    s.append(text(W / 2, -110, 'VISTA FRONTAL (lado do profissional)', 46, INK, weight='700'))
    # vista lateral
    ox = 1650; D = 550
    s.append(line(ox - 100, H, ox + D + 100, H, '#888', 6))
    s.append(rect(ox, Y(750), D, 25, '#cfae80', INK, 5))
    s.append(rect(ox + 50, Y(725), 18, 350, '#e3c9a3', INK, 4))
    s.append(rect(ox + 20, Y(725), D - 40, 725, 'none', INK, 4, 'stroke-dasharray="20 12"'))
    s.append(text(ox + D / 2, Y(220), 'lateral/pé', 36, '#666'))
    s.append(dim_h(ox, ox + D, H + 90, '550', 44, 0))
    s.append(text(ox - 20, Y(560), 'cliente', 38, '#555', 'end'))
    s.append(text(ox + D + 20, Y(560), 'profissional', 38, '#555', 'start'))
    s.append(f'<circle cx="{ox + D - 70}" cy="{Y(750)+12}" r="0"/>')
    s.append(text(ox + D / 2, -110, 'VISTA LATERAL', 46, INK, weight='700'))
    s.append('</svg>')
    return ''.join(s)

CSS = """
@page { size: A4; margin: 14mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
body { font-family: Inter, 'DejaVu Sans', sans-serif; color: #1d2a36; font-size: 9.6pt; line-height: 1.42; margin: 0; }
h1 { font-size: 22pt; margin: 0 0 4mm; letter-spacing: -0.3px; }
h2 { font-size: 12.5pt; margin: 0 0 3mm; padding-bottom: 1.5mm; border-bottom: 1.6px solid #3f5a3c; color: #22331f; }
h3 { font-size: 10.4pt; margin: 4mm 0 1.5mm; }
p { margin: 0 0 2mm; }
.page { page-break-after: always; position: relative; }
.page:last-child { page-break-after: auto; }
.cover { height: 262mm; display: flex; flex-direction: column; }
.kicker { text-transform: uppercase; letter-spacing: 2px; font-size: 8.5pt; color: #3f5a3c; font-weight: 600; }
.meta { border-top: 1px solid #ccc; margin-top: auto; padding-top: 4mm; display: grid; grid-template-columns: 1fr 1fr; gap: 2mm 8mm; font-size: 9pt; }
.meta b { display: block; font-size: 7.5pt; text-transform: uppercase; letter-spacing: 1px; color: #667; font-weight: 600; }
.alert { border-left: 3px solid #b3261e; background: #fbf1f0; padding: 2.5mm 3.5mm; margin: 3mm 0; }
.note { border-left: 3px solid #3f5a3c; background: #f2f5f1; padding: 2.5mm 3.5mm; margin: 3mm 0; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 3mm; font-size: 8.9pt; }
th, td { border: 0.6pt solid #b9c0c7; padding: 1.6mm 2mm; text-align: left; vertical-align: top; }
th { background: #eef1ee; font-weight: 600; }
td.blank { height: 8mm; }
.fig { text-align: center; margin: 2mm 0; }
.fig svg { width: 100%; height: auto; }
.cap { font-size: 8pt; color: #555; text-align: center; margin-top: 1mm; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }
.imgs img { width: 100%; border-radius: 2px; }
ol, ul { margin: 0 0 2mm; padding-left: 5mm; }
li { margin-bottom: 1mm; }
.tag { display: inline-block; font-size: 7.5pt; font-weight: 700; color: #fff; background: #3f5a3c; padding: 0.3mm 1.8mm; border-radius: 2px; margin-right: 1.5mm; }
.tag.red { background: #b3261e; }
.sign { display: grid; grid-template-columns: 1fr 1fr; gap: 14mm; margin-top: 16mm; }
.sign div { border-top: 0.8pt solid #333; padding-top: 1.5mm; font-size: 8.5pt; }
.small { font-size: 8.2pt; color: #444; }
"""

def build():
    A = b64(os.path.join(IMG, 'sala-5A-salvia-armario-carvalho.jpg'))
    B = b64(os.path.join(IMG, 'sala-5B-armario-salvia-neutra.jpg'))
    html = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Caderno de marcenaria — Sala 01</title><style>{CSS}</style></head><body>

<section class="page cover">
  <div class="kicker">Caderno técnico de marcenaria · Revisão R0</div>
  <h1 style="margin-top:6mm">Sala 01 para locação<br><span style="font-weight:400;font-size:15pt">Armário alto com chave, mesa de atendimento e aéreo opcional</span></h1>
  <p style="max-width:150mm;margin-top:3mm">Documento para <b>medição, orçamento e execução</b>. Reúne o layout, as peças, os materiais, as ferragens e as exigências de qualidade. As medidas são <b>estimadas</b> e devem ser confirmadas pelo marceneiro no local antes de qualquer corte.</p>
  <div class="imgs" style="margin-top:6mm"><img src="{A}" alt="Imagem ilustrativa da sala"></div>
  <p class="cap">Imagem ilustrativa (gerada por IA): a proporção real da sala é mais estreita. Vale o desenho técnico deste caderno.</p>
  <div class="meta">
    <div><b>Contratante</b>Hemerson H. Junkes</div>
    <div><b>Local</b>Matinhos/PR — sala do pavimento superior</div>
    <div><b>Data</b>15/12/2026</div>
    <div><b>Status</b>Estudo para medição e orçamento (não liberar para corte)</div>
  </div>
</section>

<section class="page">
  <h2>1. Objetivo e premissas</h2>
  <p>A sala será <b>alugada a outro profissional</b> (advogado, contador, psicólogo, consultor). Por isso o projeto deve ser <b>neutro, resistente ao uso, fácil de manter e com sigilo</b>: tudo que guarda documento precisa ter chave.</p>
  <table>
    <tr><th style="width:32%">Premissa</th><th>Consequência no projeto</th></tr>
    <tr><td>Sala estreita (≈ 1,70 m)</td><td>Armário <b>raso (330 mm)</b>, puxadores <b>sem saliência</b> (cava/perfil), mesa encostada na parede para garantir passagem ≥ 580 mm.</td></tr>
    <tr><td>Parede direita irregular</td><td>Armário montado <b>no prumo e no nível próprios</b>, nunca copiando a parede. Diferenças absorvidas por folga + tiras de ajuste (item 3).</td></tr>
    <tr><td>Manchas na parte baixa das paredes</td><td>Diagnóstico de umidade antes da instalação; <b>MDF RU</b> na base; folga de ventilação entre fundo e parede.</td></tr>
    <tr><td>Locação a terceiros</td><td>Fechaduras com <b>cilindro trocável</b> (troca a cada locatário); acabamento que não marque fácil; mesa independente (não fixada).</td></tr>
    <tr><td>Sala no pavimento superior, porta ≈ 0,75 m</td><td>Armário em <b>corpos menores</b> (inferior e superior separados) para subir escada e passar na porta.</td></tr>
  </table>

  <h2 style="margin-top:5mm">2. Planta baixa (layout)</h2>
  <div class="fig" style="max-width:112mm;margin:0 auto">{planta()}</div>
  <p class="cap">Cotas em milímetros. Medidas estimadas por fotos — <b>confirmar no local</b>. Linha vermelha tracejada: parede direita irregular.</p>
</section>

<section class="page">
  <h2>3. Parede irregular — como executar</h2>
  <p>A parede direita, onde fica o armário, é a mais torta da sala. O armário deve ficar <b>reto, aprumado e com frestas uniformes</b>, mesmo que a parede não esteja. Procedimento exigido:</p>
  <ol>
    <li><b>Mapear a parede</b> antes do orçamento final: régua de 2 m e nível/laser em <b>3 alturas</b> (0,10 m, 1,20 m e 2,40 m) e em pelo menos <b>4 pontos</b> ao longo do armário. Anotar o ponto <b>mais saliente</b>: ele define a linha do fundo.</li>
    <li>Conferir <b>esquadro</b> entre parede direita e parede da janela, e o <b>nível do piso</b> e do teto ao longo do armário.</li>
    <li>Montar os corpos <b>no prumo e no nível</b>, com base nivelada (sarrafo de base em MDF RU ou pés niveladores). A parede <b>não</b> é referência.</li>
    <li>Folga mínima de <b>10–15 mm</b> entre o fundo e o ponto mais saliente da parede (ventilação e umidade). Profundidade total <b>330 mm</b> contada a partir dessa linha.</li>
    <li>Fechar as diferenças com <b>tiras de ajuste recortadas no contorno real</b> (escribe/gabarito): lateral de encontro com a parede (se houver) e topo até o teto. Nada de massa, silicone grosso ou calço aparente.</li>
    <li>Fixação na parede pela <b>travessa superior</b> de cada corpo, com bucha nº 8 (mín.) e parafuso adequado, <b>sem puxar o corpo contra a parede</b> (usar calço oculto onde a parede afunda).</li>
    <li>Antes de furar: verificar com detector eletrodutos e canos.</li>
  </ol>
  <div class="alert"><span class="tag red">ATENÇÃO</span>Se a parede estiver úmida ou com mancha ativa, <b>não instalar</b> até a causa ser resolvida. MDF incha e descola a fita com umidade, mesmo o RU.</div>

  <h2 style="margin-top:5mm">4. Medição de campo (preencher no local)</h2>
  <table>
    <tr><th style="width:46%">Medida</th><th>Valor (mm)</th><th>Observação</th></tr>
    <tr><td>Largura da sala — fundo (janela) / meio / entrada</td><td class="blank"></td><td></td></tr>
    <tr><td>Largura — a 0,10 m / 1,20 m / 2,40 m do piso</td><td class="blank"></td><td></td></tr>
    <tr><td>Comprimento — lado esquerdo / lado direito</td><td class="blank"></td><td></td></tr>
    <tr><td>Pé-direito — 3 pontos ao longo do armário</td><td class="blank"></td><td></td></tr>
    <tr><td>Desvio máximo da parede direita (prumo e planeza)</td><td class="blank"></td><td></td></tr>
    <tr><td>Porta: largura livre, lado da dobradiça, sentido de abertura</td><td class="blank"></td><td></td></tr>
    <tr><td>Janela: largura, altura do peitoril, distância às paredes</td><td class="blank"></td><td></td></tr>
    <tr><td>Ar-condicionado: posição e distância à parede direita</td><td class="blank"></td><td></td></tr>
    <tr><td>Tomadas, interruptores e luminárias existentes</td><td class="blank"></td><td></td></tr>
    <tr><td>Escada e acessos: largura e curvas (transporte das peças)</td><td class="blank"></td><td></td></tr>
  </table>
</section>

<section class="page">
  <h2>5. M1 — Armário alto com chave (parede direita)</h2>
  <div style="display:grid;grid-template-columns:2.25fr 1fr;gap:4mm;align-items:start;max-width:150mm;margin:0 auto">
    <div class="fig">{elev_m1()}<div class="cap">Vista frontal (olhando a parede direita). Cotas em mm.</div></div>
    <div class="fig">{corte_m1()}<div class="cap">Corte lateral.</div></div>
  </div>
  <table>
    <tr><th style="width:28%">Item</th><th>Especificação</th></tr>
    <tr><td>Dimensões</td><td>≈ 1.450 (L) × até o teto (A) × <b>330 (P total)</b>. Duas colunas iguais (C1 e C2), cada uma com <b>corpo inferior</b> (até 1.000) e <b>corpo superior</b> (1.000 até o teto).</td></tr>
    <tr><td>Divisão</td><td>Rodapé recuado 100 mm · portas inferiores ≈ 900 · <b>nicho aberto 350</b> com LED · portas superiores ≈ 1.200 · tira de ajuste no teto.</td></tr>
    <tr><td>Estrutura</td><td>Caixas em MDF 18 mm. <b>Corpo inferior e rodapé em MDF RU</b>. Fundo 6 mm encaixado em canal + <b>travessa de fixação 18 mm</b> no topo de cada corpo.</td></tr>
    <tr><td>Prateleiras</td><td>MDF 18 mm, <b>reguláveis</b> (furação sistema 32 mm, suportes metálicos). 1 no inferior, 2 no superior. Vão interno ≈ 350 por porta — sem risco de flecha.</td></tr>
    <tr><td>Portas</td><td>MDF 18 mm, frestas uniformes 2–3 mm. Inferiores: 2 dobradiças. Superiores (≈ 1.200): <b>3 dobradiças</b>.</td></tr>
    <tr><td>Profundidade útil</td><td>≥ 290 mm para <b>pasta AZ em pé</b> (285 mm). Não reduzir abaixo disso.</td></tr>
    <tr><td>Nicho</td><td>Fundo e base no acabamento escolhido. Fita LED em perfil de alumínio embutido sob o corpo superior, com difusor; driver em local ventilado e acessível dentro do armário.</td></tr>
  </table>

</section>

<section class="page">
  <h2>6. M2 — Mesa de atendimento</h2>
  <div class="fig" style="max-width:150mm;margin:0 auto">{mesa()}</div>
  <table>
    <tr><th style="width:28%">Item</th><th>Especificação</th></tr>
    <tr><td>Dimensões</td><td>1.100 × 550 × 750 mm. <b>Mesa independente</b> (não fixada), encostada na parede direita com folga de 10 mm.</td></tr>
    <tr><td>Estrutura</td><td>Tampo 25 mm (ou 18 mm engrossado na borda). Pé lateral em painel 25 mm à esquerda; <b>gaveteiro fixo de 400 mm</b> à direita, servindo de apoio. Vão para pernas ≈ 675 mm.</td></tr>
    <tr><td>Gaveteiro</td><td>3 gavetas, corrediça telescópica 400 mm com amortecimento, <b>fechadura de travamento central</b> (trava as três).</td></tr>
    <tr><td>Painel frontal</td><td>Lado do cliente, 18 mm, altura ≈ 350 abaixo do tampo, recuado 50 mm da borda.</td></tr>
    <tr><td>Cabos</td><td>Passa-cabo Ø 60 no canto traseiro direito + calha sob o tampo até o gaveteiro.</td></tr>
  </table>
  <h2 style="margin-top:6mm">7. M3 — Aéreo sobre a mesa (opcional, orçar separado)</h2>
  <p>≈ 1.100 × 600 × 330 mm, fixado com a base a ≈ <b>1.800 mm do piso</b>, na parede direita, acima da mesa. 2 portas, 1 prateleira, fechadura. Manter <b>≥ 150 mm de distância do ar-condicionado</b> e não bloquear a saída de ar. Mesmo cuidado de prumo do item 3.</p>

</section>

<section class="page">
  <h2>8. Materiais, acabamento e ferragens</h2>
  <table>
    <tr><th style="width:28%">Item</th><th>Especificação mínima</th></tr>
    <tr><td>Chapas</td><td>MDF 18 mm de fabricante reconhecido; <b>MDF RU</b> em toda peça até 300 mm do piso e no corpo inferior. Acabamento <b>BP texturizado</b> (marca menos que o liso).</td></tr>
    <tr><td>Fita de borda</td><td>PVC 1 mm nas bordas aparentes, aplicada em coladeira; <b>todas as bordas fitadas</b>, inclusive internas e as voltadas para o piso (vedação contra umidade).</td></tr>
    <tr><td>Dobradiças</td><td>Caneco 35 mm, <b>com amortecimento</b>, de marca reconhecida. Regulagem nos 3 eixos.</td></tr>
    <tr><td>Corrediças</td><td>Telescópicas, extração total, com amortecimento.</td></tr>
    <tr><td>Puxadores</td><td><b>Cava usinada ou perfil embutido</b>. Nada saliente (circulação estreita).</td></tr>
    <tr><td>Fechaduras</td><td>Fechadura para móvel com <b>cilindro intercambiável</b>, 2 chaves por fechadura. Portas em par: uma com fechadura e outra com fecho interno. Chaveamento: a definir com o contratante.</td></tr>
    <tr><td>Iluminação do nicho</td><td>Fita LED 3000 K, perfil de alumínio com difusor, driver compatível. Ponto de energia deixado pelo eletricista.</td></tr>
    <tr><td>Fixação</td><td>Bucha nº 8 (mín.), parafusos compatíveis; calços ocultos; nada de pregos.</td></tr>
  </table>

  <h3>Opções de acabamento (escolher uma; aprovar amostra física antes do corte)</h3>
  <div class="two imgs">
    <div><img src="{A}"><p class="cap"><b>Opção A</b> — Armário e mesa em <b>carvalho claro</b>, paredes sálvia. Marca menos com o uso.</p></div>
    <div><img src="{B}"><p class="cap"><b>Opção B</b> — Armário <b>sálvia texturizado</b> com nicho em carvalho; paredes claras e sálvia na janela.</p></div>
  </div>
  <p class="small">Imagens ilustrativas: o armário real ocupa só a parte da parede indicada na planta, e a sala é mais estreita.</p>
</section>

<section class="page">
  <h2>9. Sequência da obra</h2>
  <table>
    <tr><th style="width:8%">#</th><th>Etapa</th><th style="width:26%">Responsável</th></tr>
    <tr><td>1</td><td>Diagnóstico e correção de umidade nas paredes</td><td>Contratante / pedreiro</td></tr>
    <tr><td>2</td><td>Medição de campo e mapeamento da parede (itens 3 e 4)</td><td>Marceneiro</td></tr>
    <tr><td>3</td><td>Projeto de produção + plano de corte + amostra de acabamento → <b>aprovação por escrito</b></td><td>Marceneiro → Contratante</td></tr>
    <tr><td>4</td><td>Elétrica: tomadas e rede atrás da mesa, ponto para o LED no armário, spots</td><td>Eletricista</td></tr>
    <tr><td>5</td><td>Pintura (antes da montagem; retoque final depois)</td><td>Pintor</td></tr>
    <tr><td>6</td><td>Produção, transporte e montagem; proteção do piso durante a obra</td><td>Marceneiro</td></tr>
    <tr><td>7</td><td>Regulagem, limpeza, vistoria e entrega das chaves</td><td>Marceneiro + Contratante</td></tr>
  </table>

  <h2 style="margin-top:5mm">10. Critérios de entrega (vistoria)</h2>
  <ul>
    <li>Armário no prumo e no nível (tolerância de 2 mm por metro); frestas das portas uniformes (2–3 mm).</li>
    <li>Tiras de ajuste acompanhando a parede e o teto, sem vãos visíveis &gt; 2 mm.</li>
    <li>Portas e gavetas abrindo e fechando suave, sem raspar; amortecimento funcionando.</li>
    <li>Todas as fechaduras funcionando, com 2 chaves cada, entregues ao contratante.</li>
    <li>Fita de borda sem descolamento, sem cola aparente; sem lascas, riscos ou cabeças de parafuso aparentes.</li>
    <li>LED funcionando, sem pontos escuros; driver acessível.</li>
    <li>Passagem livre ao lado da mesa ≥ 580 mm; cadeiras de cliente cabem lado a lado.</li>
    <li>Ambiente limpo, sobras retiradas.</li>
  </ul>

  <h2 style="margin-top:5mm">11. Proposta do marceneiro (preencher)</h2>
  <table>
    <tr><th>Item</th><th style="width:20%">Material (R$)</th><th style="width:20%">Mão de obra (R$)</th><th style="width:16%">Prazo</th></tr>
    <tr><td>M1 — Armário alto com chave</td><td class="blank"></td><td></td><td></td></tr>
    <tr><td>M2 — Mesa com gaveteiro</td><td class="blank"></td><td></td><td></td></tr>
    <tr><td>M3 — Aéreo (opcional)</td><td class="blank"></td><td></td><td></td></tr>
    <tr><td>Iluminação do nicho (perfil, fita, driver)</td><td class="blank"></td><td></td><td></td></tr>
    <tr><td><b>Total</b></td><td class="blank"></td><td></td><td></td></tr>
  </table>
  <p class="small">Garantia de montagem e ferragens: ______ meses. Marcas de chapa e ferragens propostas: ____________________________.</p>

  <div class="sign"><div>Contratante — Hemerson H. Junkes</div><div>Marceneiro</div></div>
</section>
</body></html>"""
    p = os.path.join(OUT, 'caderno-marcenaria-sala01.html')
    open(p, 'w', encoding='utf-8').write(html)
    print(p)

build()
