"""Projeto detalhado de marcenaria – Sala 01 (paramétrico).
Gera HTML (impresso em PDF via Chromium) com desenhos, lista de peças,
ferragens, fita de borda e plano de corte estimativo.
Uso: python3 -I gerar_projeto.py <pasta_saida>
Todas as medidas em mm. Altere PARAM após a medição de campo e gere de novo."""
import sys, os, math
OUT = sys.argv[1]

# ------------------------------------------------------------------ PARÂMETROS
PARAM = dict(
    pe_direito=2600,      # medir em 3 pontos; usar o MENOR
    comp_m1=1450,         # da frente da mesa até a parede da entrada
    prof=330,             # profundidade total com portas
    folga_teto=50,        # tira de ajuste no teto
    rodape=100, recuo_rodape=50,
    alt_inf=900,          # corpo inferior (acima do rodapé)
    nicho=350,            # base do corpo superior até a divisória (inclusive)
    folga_entrada=30,     # vão para mata-junta junto à parede da entrada
    esp=18, fundo=6, canal=8, fresta=3,
)
P = PARAM
E = P['esp']
PROF_CX = P['prof'] - E                                  # caixa sem porta
ALT_SUP = P['pe_direito'] - P['folga_teto'] - P['rodape'] - P['alt_inf']
COL = (P['comp_m1'] - E - P['folga_entrada']) / 2        # largura de cada coluna
COL = math.floor(COL)
INT = COL - 2 * E                                         # vão interno
POR_L = math.floor((COL - 2 * 1.5 - P['fresta']) / 2)     # porta (par por coluna)
POR_INF_H = P['alt_inf'] - 4
POR_SUP_H = ALT_SUP - P['nicho'] - 4
PRA_L = INT - 2; PRA_P = PROF_CX - 20
FUN_L = INT + 2 * P['canal']
TAMP_H = P['pe_direito'] - P['folga_teto']

# ------------------------------------------------------------------ PEÇAS
# (código, módulo, peça, qtd, comp, larg, material, fitaL, fitaC, obs)
# comp = sentido do veio / maior dimensão vertical da peça montada
MAT = {
 'P18': 'MDF 18 BP no padrão escolhido (A carvalho / B sálvia TX)',
 'R18': 'MDF 18 RU BP branco (resistente à umidade)',
 'P25': 'MDF 25 BP no padrão escolhido',
 'B15': 'MDF 15 BP branco',
 'P6':  'MDF 6 BP no padrão (fundo visível no nicho)',
 'B6':  'MDF 6 BP branco (fundos ocultos)',
}
ROT = {'P18': False, 'P25': False, 'P6': False, 'R18': True, 'B15': True, 'B6': True}
pecas = []
def add(*a): pecas.append(a)
# Corpos inferiores (2 colunas)
add('IN-01','Corpo inferior ×2','Lateral',4,P['alt_inf'],PROF_CX,'R18',1,1,'frente 1 mm; topo de baixo fitado (umidade)')
add('IN-02','Corpo inferior ×2','Base',2,INT,PROF_CX,'R18',1,0,'canal p/ fundo')
add('IN-03','Corpo inferior ×2','Tampo',2,INT,PROF_CX,'R18',1,0,'canal p/ fundo')
add('IN-04','Corpo inferior ×2','Prateleira regulável',2,PRA_L,PRA_P,'R18',1,0,'recuada 20 mm da frente')
add('IN-05','Corpo inferior ×2','Travessa de fixação',2,INT,100,'R18',0,0,'no topo, atrás')
add('IN-06','Corpo inferior ×2','Fundo (em canal)',2,P['alt_inf']-2*E+2*P['canal'],FUN_L,'B6',0,0,'canal 8 mm a 10 mm da traseira')
add('IN-07','Corpo inferior ×2','Porta',4,POR_INF_H,POR_L,'P18',2,2,'2 dobradiças; ver detalhe de furação')
# Corpos superiores
add('SU-01','Corpo superior ×2','Lateral',4,ALT_SUP,PROF_CX,'P18',1,0,'')
add('SU-02','Corpo superior ×2','Base (piso do nicho)',2,INT,PROF_CX,'P18',1,0,'aparente no nicho')
add('SU-03','Corpo superior ×2','Tampo',2,INT,PROF_CX,'P18',1,0,'')
add('SU-04','Corpo superior ×2','Divisória (teto do nicho)',2,INT,PROF_CX,'P18',1,0,'rebaixo p/ perfil LED na face inferior')
add('SU-05','Corpo superior ×2','Prateleira regulável',4,PRA_L,PRA_P,'P18',1,0,'')
add('SU-06','Corpo superior ×2','Travessa de fixação',2,INT,100,'P18',0,0,'no topo, atrás')
add('SU-07','Corpo superior ×2','Fundo (em canal)',2,ALT_SUP-2*E+2*P['canal'],FUN_L,'P6',0,0,'face no padrão voltada p/ frente')
add('SU-08','Corpo superior ×2','Porta',4,POR_SUP_H,POR_L,'P18',2,2,'3 dobradiças')
# Rodapé (quadro)
ROD_P = PROF_CX - P['recuo_rodape']
add('RO-01','Rodapé ×2','Frente (aparente)',2,COL,P['rodape'],'R18',2,2,'recuada 50 mm; todas as bordas fitadas')
add('RO-02','Rodapé ×2','Traseira',2,COL,P['rodape'],'R18',1,0,'borda de baixo fitada')
add('RO-03','Rodapé ×2','Travessa transversal',6,ROD_P-2*E,P['rodape'],'R18',1,0,'3 por coluna')
# Acabamentos
add('AC-01','Acabamentos','Tamponamento lateral (lado da mesa)',1,TAMP_H,P['prof'],'P18',1,2,'inteiriço do piso ao topo')
add('AC-02','Acabamentos','Mata-junta vertical (parede da entrada)',1,TAMP_H,80,'P18',1,0,'recortar no contorno da parede')
add('AC-03','Acabamentos','Tira de ajuste do teto',1,P['comp_m1'],80,'P18',1,0,'recortar no contorno do teto')
add('AC-04','Acabamentos','Sarrafo de fixação 40 mm',8,300,40,'R18',0,0,'p/ tiras de ajuste')
# Mesa
GV = 400; GV_P = 530; GV_INT = GV - 2 * E; MH = 725
add('ME-01','Mesa','Tampo',1,1100,550,'P25',2,2,'fita 1 mm / 35 mm')
add('ME-02','Mesa','Pé lateral esquerdo',1,MH,550,'P25',2,1,'frente, trás e base fitadas')
add('ME-03','Mesa','Painel frontal (lado cliente)',1,1100-25-GV,350,'P18',2,2,'recuado 50 mm da borda')
add('GV-01','Mesa – gaveteiro','Lateral',2,MH,GV_P,'P18',2,1,'')
add('GV-02','Mesa – gaveteiro','Costas (aparente p/ cliente)',1,MH,GV_INT,'P18',0,1,'')
add('GV-03','Mesa – gaveteiro','Base',1,GV_INT,GV_P-E,'P18',1,0,'a 50 mm do piso')
add('GV-04','Mesa – gaveteiro','Travessa superior',2,GV_INT,80,'P18',0,0,'fixa o tampo')
add('GV-05','Mesa – gaveteiro','Rodapé',1,GV_INT,50,'P18',2,2,'recuado 20 mm')
for i,(hf,hb) in enumerate(((140,90),(180,130),(340,280)),1):
    add(f'GV-1{i}','Mesa – gaveteiro',f'Frente gaveta {i}',1,GV-4,hf,'P18',2,2,'veio horizontal')
    add(f'GV-2{i}','Mesa – gaveteiro',f'Gaveta {i} – lateral',2,400,hb,'B15',1,0,'')
    add(f'GV-3{i}','Mesa – gaveteiro',f'Gaveta {i} – frente/traseira int.',2,GV_INT-25-30,hb,'B15',1,0,'')
    add(f'GV-4{i}','Mesa – gaveteiro',f'Gaveta {i} – fundo',1,392,GV_INT-25-30+12,'B6',0,0,'em canal')
# Aéreo (opcional)
AL, AH = 1100, 600
add('AE-01','Aéreo (opcional)','Lateral',2,AH,PROF_CX,'P18',1,0,'')
add('AE-02','Aéreo (opcional)','Base / tampo',2,AL-2*E,PROF_CX,'P18',1,0,'')
add('AE-03','Aéreo (opcional)','Prateleira',1,AL-2*E-2,PRA_P,'P18',1,0,'carga leve; p/ livros usar 25 mm')
add('AE-04','Aéreo (opcional)','Travessa de fixação',1,AL-2*E,100,'P18',0,0,'')
add('AE-05','Aéreo (opcional)','Fundo',1,AL-2*E+2*P['canal'],AH-2*E+2*P['canal'],'B6',0,0,'')
add('AE-06','Aéreo (opcional)','Porta',2,AH-3,math.floor((AL-6)/2),'P18',2,2,'2 dobradiças')

# ------------------------------------------------------------------ CÁLCULOS
def fita():
    out = {}
    for c, mod, nm, q, comp, larg, mat, fl, fc, obs in pecas:
        m = (fl * comp + fc * larg) * q / 1000
        if not m: continue
        if mat in ('P18',): k = 'PVC 1 mm × 22 mm — padrão'
        elif mat == 'P25': k = 'PVC 1 mm × 35 mm — padrão'
        else: k = 'PVC 0,45 mm × 22 mm — branco'
        opc = mod.startswith('Aéreo')
        out.setdefault(k, [0, 0]); out[k][1 if opc else 0] += m
    return out

SHEET = (2750, 1850); TRIM = 10; KERF = 4
def nest(include_opc=True):
    res = {}
    for mat in MAT:
        items = []
        for c, mod, nm, q, comp, larg, m, *_ in pecas:
            if m != mat or (not include_opc and mod.startswith('Aéreo')): continue
            for _ in range(q):
                a, b = comp, larg
                if ROT[mat] and b > a: a, b = b, a
                items.append((c, a, b))
        if not items: continue
        items.sort(key=lambda t: (-t[2], -t[1]))
        UX, UY = SHEET[0] - 2 * TRIM, SHEET[1] - 2 * TRIM
        sheets = []  # each: dict(shelves=[[y,h,x_used]], y_used, parts)
        for c, a, b in items:
            if a > UX or b > UY:
                raise SystemExit(f'peça {c} não cabe na chapa')
            best = None
            for si, s in enumerate(sheets):
                for sh in s['shelves']:
                    if sh[1] >= b and UX - sh[2] >= a:
                        w = sh[1] - b
                        if best is None or w < best[0]: best = (w, si, sh)
            if best:
                _, si, sh = best
                sheets[si]['parts'].append((c, sh[2], sh[0], a, b)); sh[2] += a + KERF
                continue
            placed = False
            for s in sheets:
                if UY - s['y'] >= b:
                    sh = [s['y'], b, a + KERF]; s['shelves'].append(sh); s['parts'].append((c, 0, s['y'], a, b))
                    s['y'] += b + KERF; placed = True; break
            if not placed:
                s = {'shelves': [[0, b, a + KERF]], 'y': b + KERF, 'parts': [(c, 0, 0, a, b)]}
                sheets.append(s)
        area = sum(a * b for _, a, b in items) / 1e6
        res[mat] = (sheets, area)
    return res

# ------------------------------------------------------------------ SVG helpers
INK='#1d2a36'; ACC='#3f5a3c'; DIM='#1a4d8f'; RED='#b3261e'; GR='#8a8f96'
def R(x,y,w,h,f='none',s=INK,sw=5,ex=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{s}" stroke-width="{sw}" {ex}/>'
def Ln(x1,y1,x2,y2,s=INK,sw=4,ex=''): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{s}" stroke-width="{sw}" {ex}/>'
def T(x,y,t,sz=40,f=INK,a='middle',w='400',ex=''): return f'<text x="{x}" y="{y}" font-size="{sz}" fill="{f}" text-anchor="{a}" font-weight="{w}" dominant-baseline="middle" {ex}>{t}</text>'
def C(x,y,r,f='none',s=INK,sw=4): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'
def DH(x1,x2,y,lab,sz=36,dy=-26):
    t=14; return Ln(x1,y,x2,y,DIM,3)+Ln(x1,y-t,x1,y+t,DIM,4)+Ln(x2,y-t,x2,y+t,DIM,4)+T((x1+x2)/2,y+dy,lab,sz,DIM)
def DV(x,y1,y2,lab,sz=36,side=1):
    t=14; return Ln(x,y1,x,y2,DIM,3)+Ln(x-t,y1,x+t,y1,DIM,4)+Ln(x-t,y2,x+t,y2,DIM,4)+T(x+side*22,(y1+y2)/2,lab,sz,DIM,'start' if side>0 else 'end')
def svg(vb, body): return f'<svg viewBox="{vb}" xmlns="http://www.w3.org/2000/svg" font-family="Inter, DejaVu Sans, sans-serif">{body}</svg>'
def hatch(i,c,g=30): return f'<pattern id="{i}" width="{g}" height="{g}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="{g}" stroke="{c}" stroke-width="5"/></pattern>'
WOOD='#efe4d2'; WHITE='#f7f7f5'; RU='#e7eef3'

# ---- D1: elevação geral M1
def d_elev():
    H=P['pe_direito']; W=P['comp_m1']; Y=lambda h:H-h
    b=['<defs>'+hatch('hn','#e5d8c3')+'</defs>']
    b.append(Ln(-150,0,W+150,0,GR,6)+Ln(-150,H,W+150,H,GR,6))
    b.append(T(-150,-30,'teto',34,GR,'start')+T(-150,H+40,'piso',34,GR,'start'))
    # tamponamento
    b.append(R(0,Y(TAMP_H),E,TAMP_H,'#d9c4a3',INK,4))
    x=E
    for ci,nm in enumerate(('C1','C2')):
        x0=x+ci*COL
        b.append(R(x0+0,Y(P['rodape']),COL,P['rodape'],'#ddd',INK,3,'stroke-dasharray="12 8"'))
        b.append(R(x0,Y(P['rodape']+P['alt_inf']),COL,P['alt_inf'],RU,INK,4))
        b.append(R(x0,Y(P['rodape']+P['alt_inf']+ALT_SUP),COL,ALT_SUP,WOOD,INK,4))
        # portas
        for k in range(2):
            dx=x0+1.5+k*(POR_L+P['fresta'])
            b.append(R(dx,Y(P['rodape']+P['alt_inf'])+2,POR_L,POR_INF_H,'#fbf8f2',INK,3))
            b.append(R(dx,Y(P['rodape']+P['alt_inf']+ALT_SUP)+2,POR_L,POR_SUP_H,'#fbf8f2',INK,3))
            b.append(T(dx+POR_L/2,Y(P['rodape']+P['alt_inf']/2),'IN-07',26,GR))
            b.append(T(dx+POR_L/2,Y(P['rodape']+P['alt_inf']+P['nicho']+POR_SUP_H/2),'SU-08',26,GR))
        ny=Y(P['rodape']+P['alt_inf']+P['nicho'])
        b.append(R(x0+E,ny+E,INT,P['nicho']-2*E,'url(#hn)',INK,3))
        b.append(Ln(x0+E+20,ny+E+8,x0+COL-E-20,ny+E+8,'#e0a100',10))
        b.append(T(x0+COL/2,Y(P['rodape']+P['alt_inf']/2)+90,f'{nm}-INF',40,ACC,w='700'))
        b.append(T(x0+COL/2,Y(P['rodape']+P['alt_inf']+P['nicho']+POR_SUP_H/2)+90,f'{nm}-SUP',40,ACC,w='700'))
    xf=E+2*COL
    b.append(R(xf,Y(TAMP_H),W-xf,TAMP_H,'#f6d7d4',RED,3))
    b.append(R(0,0,W,P['folga_teto'],'#f6d7d4',RED,3))
    b.append(T(W/2,P['folga_teto']/2,'AC-03 tira de ajuste (recortar)',24,RED))
    b.append(f'<text x="{xf+12}" y="{Y(TAMP_H/2)}" font-size="24" fill="{RED}" transform="rotate(-90 {xf+12} {Y(TAMP_H/2)})" text-anchor="middle">AC-02 mata-junta</text>')
    b.append(f'<text x="{E/2}" y="{Y(TAMP_H/2)}" font-size="24" fill="{INK}" transform="rotate(-90 {E/2} {Y(TAMP_H/2)})" text-anchor="middle" dominant-baseline="middle">AC-01</text>')
    # cotas
    xr=W+60
    b.append(DV(xr,Y(P['rodape']),H,f"{P['rodape']}",30))
    b.append(DV(xr,Y(P['rodape']+P['alt_inf']),Y(P['rodape']),f"{P['alt_inf']}",30))
    b.append(DV(xr,Y(P['rodape']+P['alt_inf']+P['nicho']),Y(P['rodape']+P['alt_inf']),f"{P['nicho']} nicho",30))
    b.append(DV(xr,Y(TAMP_H),Y(P['rodape']+P['alt_inf']+P['nicho']),f"{ALT_SUP-P['nicho']}",30))
    b.append(DV(xr,0,Y(TAMP_H),f"{P['folga_teto']}",30))
    b.append(DV(-90,0,H,f"{H}",34,-1))
    b.append(DH(0,E,H+70,f'{E}',26))
    b.append(DH(E,E+COL,H+70,f'{COL}',30)+DH(E+COL,E+2*COL,H+70,f'{COL}',30)+DH(xf,W,H+70,f"{W-xf}",26))
    b.append(DH(0,W,H+170,f'{W} (M1 total)',34))
    b.append(T(0,-110,'← lado da mesa',32,GR,'start')+T(W,-110,'parede da entrada →',32,GR,'end'))
    return svg(f'-380 -170 {W+680} {H+400}',''.join(b))

# ---- D2: corte vertical com detalhe LED
def d_corte():
    H=P['pe_direito']; D=P['prof']; Y=lambda h:H-h
    b=[]
    b.append(f'<path d="M0,0 Q-20,{H*.4} 0,{H*.6} T0,{H}" fill="none" stroke="{RED}" stroke-width="8" stroke-dasharray="24 14"/>')
    g=15; x0=g; cx=PROF_CX-g
    rb=P['rodape']; ai=P['alt_inf']
    b.append(R(x0+0,Y(rb),cx-P['recuo_rodape'],rb,'#ddd',INK,3))
    b.append(R(x0,Y(rb+ai),cx,ai,RU,INK,4))
    b.append(R(x0+cx,Y(rb+ai)+2,E,POR_INF_H,'#d9c4a3',INK,3))
    b.append(R(x0,Y(rb+ai+ALT_SUP),cx,ALT_SUP,WOOD,INK,4))
    b.append(R(x0+cx,Y(rb+ai+ALT_SUP)+2,E,POR_SUP_H,'#d9c4a3',INK,3))
    yd=Y(rb+ai+P['nicho']); b.append(R(x0,yd,cx,E,'#cfb894',INK,3))
    b.append(R(x0+cx-70,yd+E-2,40,14,'#e0a100','none',0))
    for hy in (Y(rb+ai/2),): b.append(Ln(x0+10,hy,x0+cx-25,hy,INK,8))
    for hy in (Y(rb+ai+P['nicho']+(ALT_SUP-P['nicho'])/3),Y(rb+ai+P['nicho']+2*(ALT_SUP-P['nicho'])/3)): b.append(Ln(x0+10,hy,x0+cx-25,hy,INK,8))
    b.append(R(x0+10,Y(rb+ai)+E,P['fundo'],ai-2*E,'#999','none',0))
    b.append(R(x0+10,Y(rb+ai+ALT_SUP)+E,P['fundo'],ALT_SUP-2*E,'#999','none',0))
    b.append(R(x0+16,Y(rb+ai)+E,E,100,'#bbb',INK,2))
    b.append(R(x0+16,Y(rb+ai+ALT_SUP)+E,E,100,'#bbb',INK,2))
    b.append(R(0,0,D,P['folga_teto'],'#f6d7d4',RED,3))
    b.append(DH(0,D,H+60,f'{D}',30)); b.append(DH(0,g,-60,'',20)); b.append(T(g+10,-60,f'folga {g}',26,DIM,'start'))
    b.append(T(D+30,Y(rb+ai+P['nicho']/2),'perfil LED sob a divisória',26,INK,'start'))
    b.append(T(D+30,Y(rb+ai)+60,'travessa de fixação',26,INK,'start'))
    b.append(T(D+30,Y(rb/2),f'rodapé recuado {P["recuo_rodape"]}',26,INK,'start'))
    b.append(T(D+30,Y(rb+ai/2)+40,'fundo 6 em canal',26,INK,'start'))
    return svg(f'-160 -130 900 {H+240}',''.join(b))

# ---- D3: corpo genérico (frente sem portas + lateral)
def d_corpo(alt, shelves, nicho=False, mat=RU, label=''):
    b=['<defs>'+hatch('hx','#e5d8c3')+'</defs>']
    W=COL; H=alt; Y=lambda h:H-h
    b.append(R(0,0,E,H,mat,INK,4)+R(W-E,0,E,H,mat,INK,4))
    b.append(R(E,H-E,INT,E,mat,INK,4)+R(E,0,INT,E,mat,INK,4))
    b.append(R(E,E,INT,100,'#ddd',INK,2,'stroke-dasharray="10 6"')); b.append(T(W/2,E+50,'travessa (atrás)',24,GR))
    if nicho:
        b.append(R(E,Y(P['nicho']),INT,E,mat,INK,4))
        b.append(R(E,Y(P['nicho'])+E,INT,P['nicho']-2*E,'url(#hx)','none',0))
        b.append(T(W/2,Y(P['nicho']/2),f"nicho — vão livre {P['nicho']-2*E}",26,INK))
    for s in shelves:
        b.append(R(E+1,Y(s),INT-2,E,'#fff',INK,3,'stroke-dasharray="10 6"'))
    # linhas de furação 32 mm
    top=E+60; bot=(H-P['nicho']-40) if nicho else H-E-60
    for x in (E+12,W-E-12):
        for yy in range(int(top),int(bot),32): b.append(C(x,yy,3,INK,'none',0))
    b.append(DH(0,W,H+50,f'{W}',28)); b.append(DH(E,W-E,-40,f'{INT} vão',26,-22))
    b.append(DV(-50,0,H,f'{H}',28,-1))
    # lateral (corte)
    ox=W+200; D=PROF_CX
    b.append(R(ox,0,D,H,mat,INK,4))
    b.append(Ln(ox+10,E,ox+10,H-E,'#777',6))
    b.append(Ln(ox+37,top,ox+37,bot,DIM,2,'stroke-dasharray="6 6"')+Ln(ox+D-37,top,ox+D-37,bot,DIM,2,'stroke-dasharray="6 6"'))
    b.append(DH(ox,ox+D,H+50,f'{D}',28)); b.append(DH(ox,ox+37,-40,'37',22,-20)); b.append(DH(ox+D-37,ox+D,-40,'37',22,-20))
    b.append(T(ox+D/2,H/2,'fundo em canal',22,'#555',ex=f'transform="rotate(-90 {ox+D/2} {H/2})"'))
    return svg(f'-160 -110 {W+D+330} {H+210}',''.join(b))

# ---- D4: porta (furação)
def d_porta():
    b=[]; s=0.9
    def door(ox,h,hinges,lab):
        o=[R(ox,0,POR_L,h,'#fbf8f2',INK,4)]
        for hy in hinges: o.append(C(ox+22.5,hy,17.5,'none',INK,3)); o.append(Ln(ox+22.5,hy-40,ox+22.5,hy+40,'#999',1))
        o.append(R(ox+POR_L-30,h/2-75,14,150,INK,'none',0))  # puxador cava
        o.append(C(ox+POR_L-60,h/2-130,11,'none',INK,3))
        o.append(T(ox+POR_L/2,h+60,lab,30,INK,w='600'))
        o.append(DH(ox,ox+POR_L,-40,f'{POR_L}',26,-22))
        o.append(DV(ox-40,0,h,f'{h}',26,-1))
        for hy in hinges: o.append(T(ox+60,hy,f'{int(hy)}' if hy<h/2 else '',20,DIM,'start'))
        return ''.join(o)
    hs=POR_SUP_H; hi=POR_INF_H
    b.append(door(0,hs,(100,hs/2,hs-100),'SU-08 (porta superior)'))
    b.append(door(POR_L+260,hi,(100,hi-100),'IN-07 (porta inferior)'))
    b.append(T(POR_L+260+POR_L+60,140,'● caneco Ø35, centro a 22,5 mm da borda',24,INK,'start'))
    b.append(T(POR_L+260+POR_L+60,180,'● dobradiças a 100 mm das pontas',24,INK,'start'))
    b.append(T(POR_L+260+POR_L+60,220,'● 3ª dobradiça no centro (portas altas)',24,INK,'start'))
    b.append(T(POR_L+260+POR_L+60,260,'● puxador cava junto à fresta central',24,INK,'start'))
    b.append(T(POR_L+260+POR_L+60,300,'● fechadura: furar pelo gabarito do fabricante',24,INK,'start'))
    b.append(T(POR_L+260+POR_L+60,340,'   (só numa porta do par; a outra leva trinco)',24,INK,'start'))
    return svg(f'-140 -100 {2*POR_L+260+720} {hs+200}',''.join(b))

# ---- D5: mesa
def d_mesa():
    b=[]
    # planta do tampo
    b.append(R(0,0,1100,550,'#e3c9a3',INK,5)); b.append(C(1100-70,70,30,'#fff',INK,4))
    b.append(R(1100-GV,0,GV,550,'none',GR,3,'stroke-dasharray="14 8"'))
    b.append(R(25,550-50-E,1100-25-GV,E,'none',GR,3,'stroke-dasharray="14 8"'))
    b.append(T(550,-70,'PLANTA DO TAMPO',34,INK,w='700'))
    b.append(T(1100-70,130,'passa-cabo Ø60',22,INK)); b.append(T(330,270,'lado do profissional ↑ / cliente ↓',24,GR))
    b.append(DH(0,1100,610,'1100',28)); b.append(DV(-50,0,550,'550',28,-1))
    b.append(T(1100-GV/2,300,'gaveteiro',24,GR))
    # frente (lado profissional)
    oy=820; H=750; Y=lambda h:oy+H-h
    b.append(T(550,oy-60,'VISTA DO LADO DO PROFISSIONAL',34,INK,w='700'))
    b.append(R(0,Y(750),1100,25,'#cfae80',INK,4)); b.append(R(0,Y(725),25,725,'#e3c9a3',INK,4))
    b.append(R(1100-GV,Y(725),GV,725,'#e3c9a3',INK,4))
    acc=50
    for hf in (340,180,140):
        b.append(R(1100-GV+2,Y(acc+hf),GV-4,hf,'#f1e2c9',INK,3)); b.append(R(1100-GV/2-40,Y(acc+hf)+12,80,10,INK,'none',0)); acc+=hf+3
    b.append(C(1100-GV/2+80,Y(acc-20),9))
    b.append(R(25,Y(725),1100-25-GV,350,'none',GR,3,'stroke-dasharray="14 8"')); b.append(T((1100-GV)/2,Y(560),'painel frontal ME-03 (atrás)',22,GR))
    b.append(Ln(-60,oy+H,1160,oy+H,GR,5))
    b.append(DH(1100-GV,1100,oy+H+50,f'{GV}',24)); b.append(DH(25,1100-GV,oy+H+50,f'{1100-25-GV} vão p/ pernas',24))
    b.append(DV(1160,Y(750),oy+H,'750',26))
    for i,(a,c) in enumerate(((50,340),(393,180),(576,140))): b.append(T(1100-GV-20,Y(a+c/2),f'{c}',20,DIM,'end'))
    # lateral
    ox=1450
    b.append(T(ox+275,-70,'LATERAL',34,INK,w='700'))
    b.append(R(ox,0,550,25,'#cfae80',INK,4)); b.append(R(ox,25,550,725,'#e3c9a3',INK,4))
    b.append(R(ox+50,25,E,350,'#bbb',INK,3))
    b.append(T(ox+275,400,'ME-02 pé',24,GR)); b.append(DH(ox,ox+550,790,'550',26)); b.append(DH(ox,ox+50,-25,'50',20,-18))
    b.append(T(ox-10,200,'cliente',22,GR,'end')); b.append(T(ox+560,200,'profissional',22,GR,'start'))
    # gaveta corte
    gy=920
    b.append(T(ox+GV/2,gy-70,'GAVETEIRO — CORTE',34,INK,w='700'))
    b.append(R(ox,gy,GV,725,'#f6eddc',INK,4))
    acc=50
    for hb,hf in ((280,340),(130,180),(90,140)):
        yy=gy+725-acc-hf
        b.append(R(ox+E+12.5,yy+20,GV_INT-25,hb,'#fff',INK,3)); acc+=hf+3
    b.append(T(ox+GV/2,gy+760,'caixas em MDF 15, corrediça 400 mm',20,INK))
    b.append(DH(ox+E,ox+E+12.5,gy-25,'12,5',18,-16))
    return svg(f'-140 -140 {ox+900} {oy+H+300}',''.join(b))

# ---- D6: aéreo
def d_aereo():
    b=[]
    b.append(R(0,0,AL,AH,WOOD,INK,4))
    pw=math.floor((AL-6)/2)
    for k in range(2): b.append(R(1.5+k*(pw+3),1.5,pw,AH-3,'#fbf8f2',INK,3))
    b.append(R(AL/2-12-14,AH-140,14,120,INK,'none',0))
    b.append(DH(0,AL,AH+50,f'{AL}',28)); b.append(DV(-50,0,AH,f'{AH}',28,-1))
    b.append(T(AL/2,-60,'M3 — AÉREO (opcional): base a 1.800 do piso',30,INK,w='700'))
    ox=AL+180; b.append(R(ox,0,PROF_CX,AH,WOOD,INK,4)); b.append(R(ox+PROF_CX,1.5,E,AH-3,'#d9c4a3',INK,3))
    b.append(Ln(ox+10,E,ox+10,AH-E,'#777',6)); b.append(Ln(ox+10,AH/2,ox+PROF_CX-20,AH/2,INK,8))
    b.append(DH(ox,ox+P['prof'],AH+50,f"{P['prof']}",26))
    return svg(f'-140 -120 {AL+P["prof"]+380} {AH+220}',''.join(b))

# ---- D7: plano de corte
def d_chapa(parts, idx, mat):
    W,H=SHEET; b=[R(0,0,W,H,'#fafafa',INK,6), R(TRIM,TRIM,W-2*TRIM,H-2*TRIM,'none','#bbb',2,'stroke-dasharray="10 8"')]
    used=0
    for c,x,y,a,bb in parts:
        used+=a*bb
        b.append(R(TRIM+x,TRIM+y,a,bb,'#dde7d9' if mat.startswith('P') else '#e2e8ee',INK,3))
        fs=min(46,max(18,bb/4))
        b.append(T(TRIM+x+a/2,TRIM+y+bb/2-fs*0.55,c,fs,INK,w='700'))
        if bb>70: b.append(T(TRIM+x+a/2,TRIM+y+bb/2+fs*0.6,f'{a}×{bb}',fs*0.8,'#444'))
    pct=used/((W-2*TRIM)*(H-2*TRIM))*100
    return svg(f'-10 -10 {W+20} {H+20}',''.join(b)), pct

# ------------------------------------------------------------------ FERRAGENS
FERR = [
 ('Dobradiça caneco 35 mm, reta (sobreposta), com amortecimento', 20, 4, 'IN-07 2/porta; SU-08 3/porta; AE-06 2/porta'),
 ('Calço/base para dobradiça (compatível)', 20, 4, ''),
 ('Corrediça telescópica 400 mm, extração total, com amortecimento (par)', 3, 0, 'gavetas do gaveteiro'),
 ('Fechadura p/ móvel com cilindro intercambiável (2 chaves)', 4, 1, 'uma por par de portas'),
 ('Fechadura de travamento central p/ gaveteiro (2 chaves)', 1, 0, 'trava as 3 gavetas'),
 ('Trinco/fecho de embutir para a porta passiva do par', 4, 1, ''),
 ('Suporte de prateleira metálico p/ furo Ø5 (sistema 32)', 24, 4, '4 por prateleira'),
 ('Puxador: cava usinada no MDF ou perfil de alumínio embutido', 'conforme portas/gavetas', '', '10 portas (8 sem aéreo) + 3 gavetas'),
 ('Perfil de alumínio de embutir com difusor (LED)', f'2 × {INT-5} mm', '', 'sob SU-04'),
 ('Fita LED 24 V, 3000 K, IRC ≥ 90', '1,5 m', '', ''),
 ('Fonte/driver 24 V, ≥ 20 W, em local ventilado', 1, '', 'acessível pela porta superior'),
 ('Cabo PP 2 × 0,75 + conectores', '≈ 3 m', '', 'passagem por furo Ø10 nas laterais'),
 ('Passa-cabo Ø60 mm', 1, '', 'tampo da mesa'),
 ('Calha adesiva para cabos sob o tampo', '≈ 1 m', '', ''),
 ('Parafuso de união (corpo inferior ↔ superior e coluna ↔ coluna)', 14, '', '4 por coluna entre corpos + 6 entre colunas'),
 ('Parafuso 5 × 60 + bucha nº 8 (fixação na parede)', 16, 4, 'pelas travessas; + reserva'),
 ('Confirmat 7 × 50 / cavilha 8 × 30 (montagem das caixas)', '≈ 150 / ≈ 80', '', 'estimativa'),
 ('Parafuso 3,5 × 16 (dobradiças, corrediças, ferragens)', '≈ 150', '', 'estimativa'),
 ('Sapata niveladora ou feltro (mesa)', 6, '', 'pé + gaveteiro'),
 ('Calços plásticos de nivelamento (kit)', 1, '', 'rodapé do armário'),
]

# ------------------------------------------------------------------ HTML
CSS = """
@page { size: A4; margin: 13mm 13mm 15mm 13mm; }
*{box-sizing:border-box} body{font-family:Inter,'DejaVu Sans',sans-serif;color:#1d2a36;font-size:9.2pt;line-height:1.4;margin:0}
h1{font-size:21pt;margin:0 0 3mm} h2{font-size:12pt;margin:0 0 2.5mm;padding-bottom:1.3mm;border-bottom:1.6px solid #3f5a3c;color:#22331f}
h3{font-size:10pt;margin:3.5mm 0 1.5mm} p{margin:0 0 2mm}
.page{page-break-after:always} .page:last-child{page-break-after:auto}
.kicker{text-transform:uppercase;letter-spacing:2px;font-size:8.3pt;color:#3f5a3c;font-weight:600}
table{width:100%;border-collapse:collapse;margin:1.5mm 0 3mm;font-size:8.2pt}
th,td{border:.6pt solid #b9c0c7;padding:1.1mm 1.6mm;text-align:left;vertical-align:top}
th{background:#eef1ee;font-weight:600} td.n{text-align:right;white-space:nowrap}
tr.grp td{background:#f5f2ea;font-weight:700}
.fig svg{width:100%;height:auto} .cap{font-size:7.8pt;color:#555;text-align:center;margin-top:.8mm}
.alert{border-left:3px solid #b3261e;background:#fbf1f0;padding:2mm 3mm;margin:2.5mm 0}
.note{border-left:3px solid #3f5a3c;background:#f2f5f1;padding:2mm 3mm;margin:2.5mm 0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:4mm} ul,ol{margin:0 0 2mm;padding-left:5mm} li{margin-bottom:.8mm}
.small{font-size:7.9pt;color:#444}
"""

def build():
    sh_all = nest(True); sh_sem = nest(False)
    fit = fita()
    h=[f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Projeto detalhado de marcenaria — Sala 01</title><style>{CSS}</style></head><body>']
    # ---------- capa / parâmetros
    h.append(f"""<section class="page">
<div class="kicker">Projeto detalhado de marcenaria · Revisão R1 · complementa o Caderno R0</div>
<h1 style="margin-top:5mm">Sala 01 para locação</h1>
<p style="font-size:11pt;margin-bottom:5mm">M1 armário alto com chave · M2 mesa com gaveteiro · M3 aéreo (opcional)</p>
<div class="alert"><b>NÃO LIBERADO PARA CORTE.</b> As medidas abaixo partem de levantamento por foto. Depois da medição de campo (Caderno R0, item 4), os parâmetros devem ser atualizados e o projeto reemitido como <b>R2 — liberado para corte</b>, assinado pelas duas partes. Todas as cotas em milímetros.</div>
<h2 style="margin-top:5mm">Parâmetros do projeto</h2>
<table><tr><th>Parâmetro</th><th class="n">Valor</th><th>Como definir na medição</th></tr>
<tr><td>Pé-direito de referência</td><td class="n">{P['pe_direito']}</td><td>Medir em 3 pontos ao longo do armário e usar o <b>menor</b>.</td></tr>
<tr><td>Comprimento disponível para M1</td><td class="n">{P['comp_m1']}</td><td>Da linha da frente da mesa até a parede da entrada, no ponto mais estreito.</td></tr>
<tr><td>Profundidade total (com portas)</td><td class="n">{P['prof']}</td><td>Contada a partir do ponto mais saliente da parede + folga.</td></tr>
<tr><td>Folga entre fundo e parede</td><td class="n">10–15</td><td>Ventilação e absorção da irregularidade.</td></tr>
<tr><td>Rodapé (recuo frontal)</td><td class="n">{P['rodape']} ({P['recuo_rodape']})</td><td>Nivelar com calços; piso pode não estar no nível.</td></tr>
<tr><td>Corpo inferior / corpo superior</td><td class="n">{P['alt_inf']} / {ALT_SUP}</td><td>Superior = pé-direito − folga do teto − rodapé − inferior.</td></tr>
<tr><td>Nicho (base + vão + divisória)</td><td class="n">{P['nicho']}</td><td>Vão livre {P['nicho']-2*E}.</td></tr>
<tr><td>Largura de cada coluna (C1, C2)</td><td class="n">{COL}</td><td>(M1 − tamponamento {E} − mata-junta {P['folga_entrada']}) ÷ 2.</td></tr>
<tr><td>Porta (largura)</td><td class="n">{POR_L}</td><td>Frestas de {P['fresta']} mm entre portas e 1,5 mm nas pontas.</td></tr>
<tr><td>Chapa de referência</td><td class="n">2750 × 1850</td><td>Confirmar formato com o fornecedor (algumas marcas 2750 × 1830/1840).</td></tr></table>
<h2>Índice</h2>
<ol><li>Elevação geral e corte do armário M1</li><li>Corpos inferior e superior — montagem e furação</li><li>Mesa M2 e gaveteiro</li><li>Portas — furação, puxador e fechadura</li><li>Aéreo M3 e iluminação do nicho</li><li>Lista de peças (plano de corte)</li><li>Fita de borda e ferragens</li><li>Chapas e plano de corte estimativo</li><li>Sequência de montagem e tolerâncias</li></ol>
</section>""")
    # ---------- elevação + corte
    h.append(f"""<section class="page"><h2>1. M1 — Elevação geral e corte</h2>
<div style="display:grid;grid-template-columns:2.3fr 1fr;gap:3mm;align-items:start">
<div class="fig">{d_elev()}<div class="cap">Vista frontal (olhando a parede direita). C1/C2 = colunas; INF/SUP = corpos.</div></div>
<div class="fig">{d_corte()}<div class="cap">Corte lateral.</div></div></div>
<div class="note"><b>Construção em 5 volumes</b> (cabem na escada e na porta de 0,75 m): C1-INF, C1-SUP, C2-INF, C2-SUP e o tamponamento AC-01. Rodapés como quadros soltos, nivelados antes. Tiras AC-02 e AC-03 recortadas na obra.</div>
</section>""")
    # ---------- corpos
    inf_sh=[P['alt_inf']/2]; sup_sh=[P['nicho']+(ALT_SUP-P['nicho'])/3, P['nicho']+2*(ALT_SUP-P['nicho'])/3]
    h.append(f"""<section class="page"><h2>2. Corpos — montagem e furação</h2>
<div class="grid2"><div class="fig">{d_corpo(P['alt_inf'],inf_sh,False,RU)}<div class="cap"><b>Corpo inferior (C1-INF e C2-INF)</b> — frente sem portas e lateral. MDF RU.</div></div>
<div class="fig">{d_corpo(ALT_SUP,sup_sh,True,WOOD)}<div class="cap"><b>Corpo superior (C1-SUP e C2-SUP)</b> — com nicho na parte de baixo.</div></div></div>
<ul class="small">
<li><b>Caixa:</b> laterais passantes; base, tampo e divisória entre laterais (confirmat 7×50 + cavilha 8×30). Prateleiras soltas.</li>
<li><b>Fundo:</b> 6 mm em canal de 8 mm de profundidade, a 10 mm da borda traseira (cria o espaço da folga para a parede).</li>
<li><b>Furação de prateleira:</b> sistema 32, furo Ø5 × 12, linhas a 37 mm da frente e de trás. No superior, só na área das portas.</li>
<li><b>Travessa de fixação</b> (100 mm) no topo, atrás, colada e parafusada: é por ela que o corpo vai à parede.</li>
<li><b>União dos corpos:</b> superior apoiado no inferior, alinhados pela frente, com 4 parafusos de união por coluna. Colunas unidas entre si por 6 parafusos de união.</li>
<li><b>LED:</b> rebaixo na face inferior da divisória SU-04 para o perfil de embutir; furo Ø10 na lateral para o cabo até o driver.</li></ul>
</section>""")
    # ---------- mesa + aéreo
    h.append(f"""<section class="page"><h2>3. M2 — Mesa com gaveteiro</h2>
<div class="fig">{d_mesa()}</div>
<ul class="small"><li>Mesa <b>independente</b> (não fixada), encostada na parede direita com 10 mm de folga. Sapatas niveladoras no pé e no gaveteiro.</li>
<li>Tampo apoiado no pé ME-02 e nas travessas GV-04, fixado por baixo (cantoneira ou parafuso pelas travessas) — nada aparente por cima.</li>
<li>Painel ME-03 fixado entre pé e gaveteiro: dá rigidez e esconde as pernas do lado do cliente.</li>
<li>Gaveta 3 (funda) para arquivo. Se for usar pasta suspensa, conferir o trilho com o modelo de pasta antes de produzir.</li></ul>
</section><section class="page"><h2>4. Portas — furação, puxador e fechadura</h2>
<div class="fig" style="max-width:165mm;margin:0 auto">{d_porta()}<div class="cap">Vista interna. Medidas a confirmar com o gabarito do fabricante das ferragens escolhidas.</div></div>
<h2 style="margin-top:5mm">5. M3 — Aéreo (opcional) e iluminação do nicho</h2>
<div class="fig" style="max-width:150mm;margin:0 auto">{d_aereo()}</div>
<ul class="small"><li>Aéreo pela travessa de fixação, com bucha nº 8; manter ≥ 150 mm do ar-condicionado.</li>
<li><b>LED do nicho:</b> ponto de energia (tomada) deixado pelo eletricista atrás do corpo superior de C2, a ≈ 1.450 do piso, com recorte no fundo para acesso; driver dentro do corpo superior, sobre a prateleira, acessível pela porta. Comando: tecla própria junto ao interruptor da sala ou sensor touch no perfil.</li></ul>
</section>""")
    # ---------- lista de peças
    rows=[]; cur=None; tot=0
    for c,mod,nm,q,comp,larg,mat,fl,fc,obs in pecas:
        if mod!=cur:
            rows.append(f'<tr class="grp"><td colspan="8">{mod}</td></tr>'); cur=mod
        fdesc = ' + '.join(x for x in ([f'{fl}C' if fl else ''] + [f'{fc}L' if fc else '']) if x) or '—'
        esp = {'P18':18,'R18':18,'P25':25,'B15':15,'P6':6,'B6':6}[mat]
        rows.append(f'<tr><td>{c}</td><td>{nm}</td><td class="n">{q}</td><td class="n">{int(comp)}</td><td class="n">{int(larg)}</td><td class="n">{esp}</td><td>{mat}</td><td>{fdesc}{(" · "+obs) if obs else ""}</td></tr>')
    half=len(rows)//2
    # quebra em fronteira de grupo
    cut=next(i for i,r in enumerate(rows) if 'grp' in r and '>Mesa<' in r)
    head='<tr><th>Cód.</th><th>Peça</th><th class="n">Qtd</th><th class="n">Comp.</th><th class="n">Larg.</th><th class="n">Esp.</th><th>Mat.</th><th>Fita / observação</th></tr>'
    leg='<p class="small"><b>Comp.</b> = sentido do veio (nas portas e laterais, a altura). <b>Fita:</b> “1C” = uma borda no comprimento; “2L” = duas bordas na largura. As medidas são <b>finais (peça acabada, com fita)</b>; o desconto da fita no corte fica a cargo do marceneiro, conforme a coladeira dele.</p>'
    h.append(f'<section class="page"><h2>6. Lista de peças (1/2)</h2>{leg}<table>{head}{"".join(rows[:cut])}</table></section>')
    h.append(f'<section class="page"><h2>6. Lista de peças (2/2)</h2><table>{head}{"".join(rows[cut:])}</table>'
             '<table><tr><th>Código de material</th><th>Descrição</th></tr>'+''.join(f'<tr><td>{k}</td><td>{v}</td></tr>' for k,v in MAT.items())+'</table></section>')
    # ---------- fita, chapas, ferragens
    fr=''.join(f'<tr><td>{k}</td><td class="n">{v[0]*1.15:.1f}</td><td class="n">{v[1]*1.15:.1f}</td></tr>' for k,v in fit.items())
    cr=''
    for mat in MAT:
        if mat not in sh_all: continue
        s1,a1=sh_all[mat]; s0=sh_sem.get(mat,([],0))
        cr+=f'<tr><td>{mat}</td><td>{MAT[mat]}</td><td class="n">{s0[1]:.2f}</td><td class="n">{len(s0[0])}</td><td class="n">{a1:.2f}</td><td class="n">{len(s1)}</td></tr>'
    ferr=''.join(f'<tr><td>{d}</td><td class="n">{q}</td><td class="n">{("+"+str(o)) if o not in ("",0) else ""}</td><td>{obs}</td></tr>' for d,q,o,obs in FERR)
    h.append(f"""<section class="page"><h2>7. Fita de borda e ferragens</h2>
<h3>Fita de borda (metros, já com 15% de perda)</h3>
<table><tr><th>Tipo</th><th class="n">Sem aéreo</th><th class="n">Só o aéreo</th></tr>{fr}</table>
<h3>Ferragens e acessórios</h3>
<table><tr><th>Item</th><th class="n">Qtd</th><th class="n">Aéreo</th><th>Observação</th></tr>{ferr}</table>
<p class="small">Ferragens de marca reconhecida. Dobradiças e corrediças com amortecimento em todas as portas e gavetas.</p></section>""")
    # ---------- plano de corte
    CHAPAS=f'''<h3>Chapas necessárias (estimativa)</h3>
<table><tr><th>Cód.</th><th>Material</th><th class="n">m² sem aéreo</th><th class="n">Chapas</th><th class="n">m² com aéreo</th><th class="n">Chapas</th></tr>{cr}</table>
<p class="small">Fundos de 6 mm em sobras de chapa são possíveis; meia chapa onde o fornecedor vender. Quantidades finais saem do software de corte do marceneiro.</p>
'''
    blocks=[]
    for mat in MAT:
        if mat not in sh_all: continue
        sheets,_=sh_all[mat]
        for i,s in enumerate(sheets,1):
            sv,pct=d_chapa(s['parts'],i,mat)
            blocks.append(f'<div style="break-inside:avoid;margin-bottom:3mm"><div class="small"><b>{mat}</b> — chapa {i}/{len(sheets)} · aproveitamento ≈ {pct:.0f}%</div><div class="fig">{sv}</div></div>')
    for k in range(0,len(blocks),4):
        h.append('<section class="page"><h2>8. Chapas e plano de corte estimativo'+(' (cont.)' if k else '')+'</h2>'
                 +('<p class="small">Algoritmo simples por faixas, sem girar peças de padrão madeirado (veio no comprimento da chapa). Refilo 10 mm, serra 4 mm. Serve para quantificar chapas; o marceneiro otimiza no software dele.</p>' if not k else '')
                 +(CHAPAS if not k else '')+'<div class="grid2">'+''.join(blocks[k:k+4])+'</div></section>')
    # ---------- montagem
    h.append(f"""<section class="page"><h2>9. Sequência de montagem e tolerâncias</h2>
<ol>
<li>Conferir parede (umidade resolvida), piso e teto. Marcar na parede a <b>linha do fundo</b> (ponto mais saliente + folga) e a <b>linha de nível</b> a 1.000 mm.</li>
<li>Assentar e <b>nivelar os quadros de rodapé</b> com calços; parafusar entre si.</li>
<li>Montar C1-INF e C2-INF sobre os rodapés, no prumo; unir as colunas; fixar pelas travessas na parede <b>sem puxar o corpo</b> (calço oculto onde a parede afunda).</li>
<li>Montar C1-SUP e C2-SUP sobre os inferiores, alinhados pela frente; unir corpos e colunas; fixar pelas travessas.</li>
<li>Instalar tamponamento AC-01 (lado da mesa) colado/parafusado por dentro; recortar e instalar AC-02 e AC-03 com sarrafos AC-04.</li>
<li>Passar o cabo e instalar perfil, fita e driver do LED; testar antes de fechar.</li>
<li>Pendurar portas, regular frestas; instalar fechaduras, trincos e puxadores; distribuir prateleiras.</li>
<li>Montar a mesa e o gaveteiro, regular gavetas e sapatas; instalar passa-cabo e calha.</li>
<li>Aéreo (se houver): linha a 1.800 do piso, nível, fixar e regular portas.</li>
<li>Limpeza, vistoria com o contratante (Caderno R0, item 10) e entrega de todas as chaves.</li></ol>
<table><tr><th>Tolerâncias de entrega</th><th class="n">Limite</th></tr>
<tr><td>Prumo e nível dos corpos</td><td class="n">≤ 2 mm/m</td></tr>
<tr><td>Fresta entre portas / nas pontas</td><td class="n">3 ± 1 / 1,5 ± 0,5 mm</td></tr>
<tr><td>Desalinhamento entre portas vizinhas (face e topo)</td><td class="n">≤ 1 mm</td></tr>
<tr><td>Vão visível entre tiras de ajuste e parede/teto</td><td class="n">≤ 2 mm</td></tr>
<tr><td>Diferença de profundidade entre colunas na frente</td><td class="n">≤ 1 mm</td></tr></table>
<div class="note">Este projeto é um detalhamento de referência elaborado sem medição de campo e sem visita técnica. Cabe ao marceneiro validar medidas, sistema construtivo e compatibilidade das ferragens antes da produção, e emitir o projeto de produção para aprovação.</div>
</section></body></html>""")
    p=os.path.join(OUT,'projeto-detalhado-marcenaria-sala01.html'); open(p,'w',encoding='utf-8').write(''.join(h)); print(p)
    # resumo no terminal
    print('COL',COL,'INT',INT,'POR_L',POR_L,'ALT_SUP',ALT_SUP,'POR_SUP_H',POR_SUP_H)
    for m,(s,a) in sh_all.items(): print(m,len(s),'chapas',round(a,2),'m2')

build()
