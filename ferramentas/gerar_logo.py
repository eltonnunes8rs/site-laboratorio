import math, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
OUT = sys.argv[1]
F = TTFont('/usr/share/fonts/opentype/inter/Inter-Black.otf')
GS = F.getGlyphSet(); CMAP = F.getBestCmap(); UPM = F['head'].unitsPerEm
CAP = F['OS/2'].sCapHeight
VERDE, ESC, CLARO = '#1C8440', '#01662D', '#2FA65A'

def glyph(ch):
    g = GS[CMAP[ord(ch)]]; p = SVGPathPen(GS); g.draw(p); return p.getCommands(), g.width

def arc_text(txt, R, cap, top=True, track=0.06, cx=256, cy=256, fill=VERDE):
    s = cap / CAP
    gl = [glyph(c) for c in txt]
    lens = [w*s + (cap*track if c != ' ' else 0) for (d,w),c in zip(gl, txt)]
    total = sum(lens) - cap*track
    Rm = R + (cap/2 if top else -cap/2)
    ang = -math.degrees(total/2/Rm)
    out = []
    for (d,w),L,c in zip(gl,lens,txt):
        mid = ang + math.degrees((w*s/2)/Rm)
        if d:
            if top:
                t = f'translate({cx} {cy}) rotate({mid:.3f}) translate({-w*s/2:.2f} {-R}) scale({s:.5f} {-s:.5f})'
            else:
                t = f'translate({cx} {cy}) rotate({-mid:.3f}) translate({-w*s/2:.2f} {R}) scale({s:.5f} {-s:.5f})'
            out.append(f'<path transform="{t}" d="{d}"/>')
        ang += math.degrees(L/Rm)
    return f'<g fill="{fill}">' + ''.join(out) + '</g>'

def line_text(txt, x, y, cap, track=0.0, fill=ESC):
    s = cap / CAP; out = []
    for c in txt:
        d, w = glyph(c)
        if d: out.append(f'<path transform="translate({x:.2f} {y}) scale({s:.5f} {-s:.5f})" d="{d}"/>')
        x += w*s + cap*track
    return f'<g fill="{fill}">' + ''.join(out) + '</g>', x

def dna(R0=122, A=7.5, n=22, cx=256, cy=256):
    pts = lambda ph: ' '.join(f'{cx+(R0+A*math.sin(n*t+ph))*math.cos(t):.2f},{cy+(R0+A*math.sin(n*t+ph))*math.sin(t):.2f}' for t in [i*2*math.pi/720 for i in range(721)])
    rungs = []
    for k in range(n*2):
        t = (k+0.5)*math.pi/n
        a = R0 + A*math.sin(n*t); b = R0 - A*math.sin(n*t)
        rungs.append(f'M{cx+a*math.cos(t):.2f},{cy+a*math.sin(t):.2f}L{cx+b*math.cos(t):.2f},{cy+b*math.sin(t):.2f}')
    return (f'<g fill="none" stroke="{VERDE}" stroke-linecap="round"><polyline points="{pts(0)}" stroke-width="4.5"/>'
            f'<polyline points="{pts(math.pi)}" stroke-width="4.5"/><path d="{"".join(rungs)}" stroke-width="2.4" opacity=".75"/></g>')

def micro():
    parts = [('M232,128L238,152',16),('M238,152L262,250',24),('M262,250L266,268',12),
             ('M302,306C342,284 340,222 286,198',20),('M206,272L300,272',10),('M302,300L302,318',16),('M202,322L326,322',18),
             ('M250,198L282,206',10)]
    g = lambda col, add: ''.join(f'<path d="{d}" stroke="{col}" stroke-width="{w+add}"/>' for d,w in parts)
    return f'<g transform="translate(262 238) scale(.62) translate(-266 -225)" fill="none" stroke-linecap="round" stroke-linejoin="round">{g(VERDE,10)}{g("#fff",0)}</g>'

def cruz():
    return f'<path fill="{VERDE}" d="M228 160h56v68h68v56h-68v68h-56v-68h-68v-56h68z" rx="6"/>'

def crescente(a1, a2, rin, wmax, pico=0.5, cx=256, cy=256, n=160):
    out, inn = [], []
    for k in range(n+1):
        f = k/n; a = math.radians(a1 + (a2-a1)*f)
        # espessura: zero nas pontas, máxima no "pico"
        g = (f/pico) if f <= pico else ((1-f)/(1-pico))
        w = wmax * math.sin(g*math.pi/2) ** 1.3
        out.append((cx+(rin+w)*math.cos(a), cy+(rin+w)*math.sin(a)))
        inn.append((cx+rin*math.cos(a), cy+rin*math.sin(a)))
    pts = out + inn[::-1]
    return 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts) + 'Z'

def swoosh(uid):
    # dois arcos separados (não se encostam): escuro à esquerda/baixo, claro em cima/direita
    escuro = crescente(206, 46, 220, 35, pico=0.42)
    claro = crescente(250, 382, 220, 26, pico=0.45)
    return (f'<defs><linearGradient id="g1{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VERDE}"/><stop offset="1" stop-color="{ESC}"/></linearGradient>'
            f'<linearGradient id="g2{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CLARO}"/><stop offset="1" stop-color="{VERDE}"/></linearGradient></defs>'
            f'<circle cx="256" cy="256" r="212" fill="#fff"/>'
            f'<path d="{escuro}" fill="url(#g1{uid})"/><path d="{claro}" fill="url(#g2{uid})"/>')

def emblema(uid, comDna=True, comTexto=True):
    s = swoosh(uid)
    if comDna: s += dna()
    s += cruz() + micro()
    if comTexto:
        s += arc_text('LABORATÓRIO', 152, 32, top=True, track=0.10)
        s += arc_text('PALMA SOLA', 190, 38, top=False, track=0.08)
    return s

svg = lambda vb, body, w='', h='': f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"{w}{h}>{body}</svg>'
open(f'{OUT}/logo-selo.svg','w').write(svg('0 0 512 512', emblema('a')))
# ícone: sem texto, emblema ampliado
def icone_g(uid):
    return swoosh(uid) + dna(R0=196, A=8, n=34) + '<g transform="translate(256 256) scale(1.55) translate(-256 -256)">' + cruz() + micro() + '</g>'
open(f'{OUT}/icone.svg','w').write(svg('0 0 512 512', icone_g('b')))
t1, x1 = line_text('LABORATÓRIO', 180, 66, 22, track=0.32, fill=VERDE)
t2, x2 = line_text('PALMA SOLA', 178, 116, 42, track=0.02, fill=ESC)
W = int(max(x1, x2) + 6)
open(f'{OUT}/logo-horizontal.svg','w').write(svg(f'0 0 {W} 160', f'<g transform="scale(0.3125)">{icone_g("c")}</g>' + t1 + t2))
t1b,_ = line_text('LABORATÓRIO', 180, 66, 22, track=0.32, fill='#9FD3B0')
t2b,_ = line_text('PALMA SOLA', 178, 116, 42, track=0.02, fill='#FFFFFF')
open(f'{OUT}/logo-horizontal-branco.svg','w').write(svg(f'0 0 {W} 160', f'<g transform="scale(0.3125)">{icone_g("d")}</g>' + t1b + t2b))
print('ok', W)
