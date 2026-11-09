"""Desenhos do tema Itachi: arte original, inspirada no Mangekyō Sharingan, nos corvos e nas nuvens da Akatsuki.

Uso: python gerar-itachi.py [pasta de saída] [--previa]
Gera: sharingan.svg      ícone do botão do menu e da tela de login
      papel-itachi.svg   papel de parede 1920x1080: lua vermelha com o Mangekyō, corvos, poste e telhados
      papel-tsukuyomi.svg o mesmo nas cores invertidas do Tsukuyomi (céu vermelho, lua preta)
      itachi.ans         o olho no terminal (meio-blocos, cores de 24 bits)
      tsukuyomi.ans      o olho invertido (íris preta, desenho vermelho), para o modo tsukuyomi
      kali-itachi.ico    ícone do atalho "Kali Linux" no Windows (16 a 256 px)
      foto-itachi.png    foto do usuário no Kali (256 px, o olho sobre fundo escuro)
      previa-arte.html   (só com --previa) os dois .ans num navegador, para conferir
Os mesmos números desenham o olho em todos (FORA, DENTRO, PUPILA e ANEL). Sem bibliotecas: o PNG e o ICO são
montados aqui mesmo (leva uns segundos por causa do ícone e da foto).
"""
import math
import os
import random
import struct
import sys
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SAIDA = ARGS[0] if ARGS else AQUI
PREVIA = '--previa' in sys.argv

# ------------------------------------------------------------------ o Mangekyō (raio 1, centro 0,0, y para baixo)
PUPILA = 0.25          # disco preto do centro
ANEL = 0.90            # o anel preto vai de ANEL até 1
# uma lâmina, em (raio, graus): borda de fora (base -> ponta) e de dentro (ponta -> base), curvas cúbicas
FORA = [(PUPILA, -34), (0.70, -36), (1.04, 26), (0.93, 86)]
DENTRO = [(0.93, 86), (0.66, 66), (0.44, 52), (PUPILA, 56)]
PRETO = (12, 10, 13)
# cores do olho: íris (degradê do centro para fora), desenho (lâminas e pupila), anel, borda de fora, brilho e o
# fundo do terminal onde ele aparece (a beirada do círculo se mistura com esse fundo)
OLHO = {'iris': [(0.0, (255, 92, 104)), (0.42, (222, 26, 52)), (0.90, (112, 8, 24))],
        'desenho': PRETO, 'anel': PRETO, 'borda': (96, 10, 24), 'brilho': 0.6,
        'fundo': (12, 10, 13)}                               # Background do Itachi.colorscheme
OLHO_TSUKUYOMI = {'iris': [(0.0, (46, 16, 22)), (0.90, (8, 5, 7))],
                  'desenho': (232, 34, 58), 'anel': (8, 5, 7), 'borda': (244, 236, 236), 'brilho': 0.35,
                  'fundo': (161, 14, 34)}                    # Background do Tsukuyomi.colorscheme


def polar(r, graus):
    a = math.radians(graus)
    return r * math.cos(a), r * math.sin(a)


def laminas():
    """As três lâminas, cada uma (4 pontos da borda de fora, 4 da borda de dentro) em x, y."""
    return [([polar(r, a + k * 120) for r, a in FORA], [polar(r, a + k * 120) for r, a in DENTRO]) for k in range(3)]


def caminho_laminas():
    def f(p):
        return f'{p[0]:.4f} {p[1]:.4f}'
    return ''.join(f'M{f(a[0])}C{f(a[1])} {f(a[2])} {f(a[3])}C{f(b[1])} {f(b[2])} {f(b[3])}Z' for a, b in laminas())


def bezier(p0, p1, p2, p3, n=60):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


POLIGONOS = [bezier(*a) + bezier(*b)[1:] for a, b in laminas()]


def no_poligono(x, y, pol):
    dentro = False
    j = len(pol) - 1
    for i in range(len(pol)):
        xi, yi = pol[i]
        xj, yj = pol[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            dentro = not dentro
        j = i
    return dentro


def mistura(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def cor_iris(r, iris):
    for (r0, c0), (r1, c1) in zip(iris, iris[1:]):
        if r <= r1:
            return mistura(c0, c1, (r - r0) / (r1 - r0))
    return iris[-1][1]


def amostra(x, y, olho=OLHO, lamina=None):
    """Cor do olho no ponto (x, y) do círculo de raio 1; None fora dele. lamina: já se sabe se cai numa lâmina."""
    r = math.hypot(x, y)
    if r > 1:
        return None
    if r >= 0.955:              # borda de fora, para o anel escuro não sumir no fundo
        return olho['borda']
    if lamina is None:
        lamina = any(no_poligono(x, y, p) for p in POLIGONOS)
    if r >= ANEL:
        cor = olho['anel']
    elif r <= PUPILA or lamina:
        cor = olho['desenho']
    else:
        cor = cor_iris(r, olho['iris'])
    d = math.hypot(x + 0.40, y + 0.44)      # brilho no canto de cima, à esquerda
    if d < 0.15:
        cor = mistura(cor, (255, 238, 238), olho['brilho'] * (1 - d / 0.15))
    return cor


# ------------------------------------------------------------------ o olho no terminal (itachi.ans, tsukuyomi.ans)
def raster(olho=OLHO, largura=40, altura=38, ss=4):
    """Imagem de largura x altura pixels (cada caractere = 1 x 2 pixels; altura menor compensa a célula alta)."""
    fundo = olho['fundo']
    img = []
    for py in range(altura):
        linha = []
        for px in range(largura):
            soma, n = [0.0, 0.0, 0.0], 0
            for sy in range(ss):
                for sx in range(ss):
                    c = amostra((px + (sx + 0.5) / ss) / largura * 2 - 1, (py + (sy + 0.5) / ss) / altura * 2 - 1, olho)
                    if c:
                        soma = [s + v for s, v in zip(soma, c)]
                        n += 1
            t = n / (ss * ss)
            if t < 0.3:
                linha.append(None)
            else:   # a borda se mistura com o fundo do terminal (antisserrilhado)
                linha.append(tuple(round(fundo[i] + (soma[i] / n - fundo[i]) * t) for i in range(3)))
        img.append(linha)
    return img


# ------------------------------------------------------------------ ícone do Windows e foto do usuário
def faixas_laminas(n):
    """Para cada linha de uma grade n x n (o olho ocupando tudo), os trechos [x0, x1) que caem nas lâminas."""
    faixas = []
    for py in range(n):
        y = (py + 0.5) / n * 2 - 1
        trechos = []
        for pol in POLIGONOS:
            cruza = sorted(x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                           for (x1, y1), (x2, y2) in zip(pol, pol[1:] + pol[:1]) if (y1 > y) != (y2 > y))
            trechos += list(zip(cruza[0::2], cruza[1::2]))
        faixas.append(trechos)
    return faixas


def grade_rgba(n, raio=1.0, fundo=None):
    """Grade n x n de (r, g, b, a): o olho com o raio dado (1 = encosta nas bordas), sobre fundo transparente ou
    sobre a cor de fundo."""
    faixas = faixas_laminas(n)            # o olho ocupa a grade inteira; com raio < 1, escala as coordenadas
    img = []
    for py in range(n):
        linha = []
        for px in range(n):
            x = ((px + 0.5) / n * 2 - 1) / raio
            y = ((py + 0.5) / n * 2 - 1) / raio
            if math.hypot(x, y) > 1:
                linha.append(fundo + (255,) if fundo else (0, 0, 0, 0))
                continue
            qy = min(n - 1, max(0, int((y + 1) / 2 * n)))
            lamina = any(a <= x < b for a, b in faixas[qy])
            linha.append(tuple(round(v) for v in amostra(x, y, OLHO, lamina)) + (255,))
        img.append(linha)
    return img


def reduz(img, tam):
    """Média de cada bloco (com o alfa pesando), de n x n para tam x tam."""
    k = len(img) // tam
    out = []
    for ty in range(tam):
        linha = []
        for tx in range(tam):
            r = g = b = a = 0
            for y in range(ty * k, ty * k + k):
                for px in img[y][tx * k:tx * k + k]:
                    r += px[0] * px[3]
                    g += px[1] * px[3]
                    b += px[2] * px[3]
                    a += px[3]
            linha.append((round(r / a), round(g / a), round(b / a), round(a / (k * k))) if a else (0, 0, 0, 0))
        out.append(linha)
    return out


def png(img):
    alt, larg = len(img), len(img[0])
    cru = b''.join(b'\0' + bytes(v for px in linha for v in px) for linha in img)

    def bloco(tipo, dados):
        return struct.pack('>I', len(dados)) + tipo + dados + struct.pack('>I', zlib.crc32(tipo + dados))
    return (b'\x89PNG\r\n\x1a\n' + bloco(b'IHDR', struct.pack('>IIBBBBB', larg, alt, 8, 6, 0, 0, 0))
            + bloco(b'IDAT', zlib.compress(cru, 9)) + bloco(b'IEND', b''))


def ico(imagens):
    """ICO com uma imagem PNG por tamanho (o Windows lê assim desde o Vista)."""
    cab = struct.pack('<HHH', 0, 1, len(imagens))
    pos = 6 + 16 * len(imagens)
    entradas, dados = b'', b''
    for tam, d in imagens:
        entradas += struct.pack('<BBBBHHII', tam % 256, tam % 256, 0, 0, 1, 32, len(d), pos)
        pos += len(d)
        dados += d
    return cab + entradas + dados


def ansi(img):
    def sgr(c, fundo=False):
        return '\x1b[%d;2;%d;%d;%dm' % ((48 if fundo else 38,) + c)
    linhas, htm = [], []
    for y in range(0, len(img), 2):
        cima, baixo = img[y], img[y + 1] if y + 1 < len(img) else [None] * len(img[y])
        s, h, fg_at, bg_at = [], [], None, 'início'
        for t, b in zip(cima, baixo):
            if t is None and b is None:
                c, fg, bg = ' ', None, None
            elif b is None:
                c, fg, bg = '▀', t, None
            elif t is None:
                c, fg, bg = '▄', b, None
            elif t == b:
                c, fg, bg = '█', t, None
            else:
                c, fg, bg = '▀', t, b
            if bg != bg_at:
                s.append('\x1b[49m' if bg is None else sgr(bg, True))
                bg_at = bg
            if fg is not None and fg != fg_at:
                s.append(sgr(fg))
                fg_at = fg
            s.append(c)
            ct = '#%02x%02x%02x' % t if t else 'transparent'
            cb = '#%02x%02x%02x' % b if b else 'transparent'
            h.append(f"<i style='background:linear-gradient({ct} 50%,{cb} 50%)'></i>")
        s.append('\x1b[0m')
        linhas.append(''.join(s))
        htm.append(''.join(h))
    return '\n'.join(linhas) + '\n', '<br>'.join(htm)


# ------------------------------------------------------------------ ícone (sharingan.svg)
def icone():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <radialGradient id="iris" cx="0" cy="0" r="{ANEL}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#ff5c68"/>
      <stop offset=".47" stop-color="#de1a34"/>
      <stop offset="1" stop-color="#700818"/>
    </radialGradient>
  </defs>
  <g transform="translate(128 128) scale(122)">
    <circle r="1" fill="#0c0a0d"/>
    <circle r="{ANEL}" fill="url(#iris)"/>
    <path d="{caminho_laminas()}" fill="#0c0a0d"/>
    <circle r="{PUPILA}" fill="#0c0a0d"/>
    <ellipse cx="-.40" cy="-.44" rx=".12" ry=".09" transform="rotate(-40 -.40 -.44)" fill="#fff" opacity=".55"/>
  </g>
</svg>
'''


# ------------------------------------------------------------------ papéis de parede
def espelhado(inicio, segmentos, eixo=100):
    """Caminho simétrico: a metade esquerda (início + segmentos L/Q/C) e a mesma metade espelhada, de volta ao início."""
    def p(q):
        return f'{q[0]:g} {q[1]:g}'

    def m(q):
        return 2 * eixo - q[0], q[1]
    d = [f'M{p(inicio)}'] + [cmd + ' '.join(p(q) for q in pts) for cmd, *pts in segmentos]
    fins = [inicio] + [seg[-1] for seg in segmentos]
    for i in range(len(segmentos) - 1, -1, -1):
        cmd, *pts = segmentos[i]
        d.append(cmd + ' '.join(p(q) for q in [m(c) for c in pts[:-1]][::-1] + [m(fins[i])]))
    return ''.join(d) + 'Z'


# corvo visto de baixo, asas abertas, bico para cima (200 x 102, centro em 100, 55)
CORVO = espelhado((100, 4), [
    ('L', (95, 14)), ('Q', (89, 18), (89, 28)), ('Q', (89, 34), (86, 38)),               # bico, cabeça, pescoço
    ('C', (72, 30), (56, 18), (42, 18)), ('C', (30, 18), (16, 24), (2, 34)),             # frente da asa
    ('L', (17, 37)), ('L', (4, 44)), ('L', (19, 46)), ('L', (8, 53)), ('L', (23, 54)),   # penas da ponta
    ('L', (16, 61)), ('L', (32, 59)),
    ('Q', (42, 64), (50, 59)), ('Q', (60, 64), (68, 59)), ('Q', (78, 64), (87, 58)),     # trás da asa
    ('Q', (91, 70), (90, 80)), ('L', (80, 101)), ('Q', (90, 106), (100, 104)),           # corpo e cauda
])
# pena preta caindo (30 x 108, ponta para cima) e o talo
PENA = ('M15 0C24 10 28 34 25 58L29 62L23 64C22 74 19 84 16 92L15 108L14 92C10 84 6 74 5 66L0 64L5 60'
        'C2 40 6 14 15 0Z')
TALO = 'M15 8Q17 52 15 106'
# figura de capa no alto do poste, pés em (0, 0), 170 de altura, capa ao vento para a direita
FIGURA = [
    'M-16 -134L16 -134Q27 -131 31 -121Q40 -88 52 -56Q60 -42 74 -32L58 -30L67 -22L46 -23L50 -16L22 -18'
    'L-33 -18Q-38 -68 -31 -112Q-28 -129 -16 -134Z',                                      # capa
    'M-13 -147L13 -147L17 -131L-17 -131Z',                                              # gola alta
    'M0 -170C9 -170 13 -162 12 -153C12 -147 9 -143 5 -141L-5 -141C-9 -143 -12 -147 -12 -153C-13 -162 -9 -170 0 -170Z',
    'M-12 -158C-16 -150 -16 -140 -13 -132L-9 -138C-11 -146 -11 -152 -9 -158ZM12 -158C16 -150 16 -140 13 -132L9 -138'
    'C11 -146 11 -152 9 -158Z',                                                          # franja dos lados
    'M8 -150C20 -150 30 -146 40 -136C44 -132 50 -131 56 -133C50 -126 41 -127 35 -132C28 -139 18 -144 8 -145Z',  # rabo de cavalo
    'M10 -162C22 -168 34 -164 46 -168C40 -160 28 -160 12 -158ZM10 -159C22 -160 34 -154 44 -156C38 -150 26 -152 11 -155Z',
    'M-13 -20L-5 -20L-6 0L-15 0ZM5 -20L13 -20L15 0L6 0Z',                                # pernas
]
NUVEM = [(0, 0, 44), (50, -26, 56), (112, -12, 46), (156, 10, 32), (-40, 16, 30), (60, 24, 40), (118, 26, 30),
         (-62, 30, 16), (178, 32, 15)]                                      # nuvem da Akatsuki: círculos unidos


def nuvem(x, y, escala, preenche, contorno, borda=9, girar=0, opacidade=1):
    """Os círculos maiores pintados com o contorno e os menores por cima: sobra só a borda de fora."""
    t = f'translate({x} {y}) rotate({girar}) scale({escala})'
    fundo = ''.join(f'<circle cx="{cx}" cy="{cy}" r="{r + borda}"/>' for cx, cy, r in NUVEM)
    frente = ''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for cx, cy, r in NUVEM)
    return (f'<g transform="{t}" opacity="{opacidade}"><g fill="{contorno}">{fundo}</g><g fill="{preenche}">{frente}</g>'
            f'<path d="M-46 30Q-30 44 -8 38M150 36Q168 46 186 34" fill="none" stroke="{contorno}" stroke-width="5"'
            f' stroke-linecap="round"/></g>')


def casa(x, w, yb, rnd, chao=1080):
    """Casa com telhado japonês: águas retas, beirais virados para cima e cume reto."""
    h = min(rnd.uniform(.22, .30) * w, 58)
    topo = yb - h
    e = rnd.uniform(.08, .13) * w + 6
    xa, xb, m1, m2 = x - e, x + w + e, x + w * .36, x + w * .64
    n = lambda v: f'{v:.0f}'
    return (f'M{n(xa)} {n(yb - 10)}Q{n(x + w * .04)} {n(yb + 2)} {n(x + w * .15)} {n(yb - h * .22)}'
            f'L{n(m1)} {n(topo)}L{n(m1 - 4)} {n(topo - 4)}L{n(m2 + 4)} {n(topo - 4)}L{n(m2)} {n(topo)}'
            f'L{n(x + w * .85)} {n(yb - h * .22)}Q{n(x + w * .96)} {n(yb + 2)} {n(xb)} {n(yb - 10)}'
            f'L{n(xb - 8)} {n(yb + 1)}L{n(x + w)} {n(yb + 3)}L{n(x + w)} {chao}L{n(x)} {chao}L{n(x)} {n(yb + 3)}'
            f'L{n(xa + 8)} {n(yb + 1)}Z')


def telhados(rnd, chao=1080):
    """Silhueta da vila de ponta a ponta; casas baixas perto do poste, alguns sobrados."""
    partes, x = [], -40
    while x < 1960:
        w = rnd.randint(130, 240)
        perto_poste = 1150 < x + w / 2 < 1430
        alto = rnd.randint(36, 60) if perto_poste else rnd.randint(64, 128)
        partes.append(casa(x, w, chao - alto, rnd, chao))
        if not perto_poste and rnd.random() < .4:
            w2 = w * .56
            partes.append(casa(x + (w - w2) / 2, w2, chao - alto - rnd.randint(52, 66), rnd, chao))
        x += w + rnd.randint(-16, 24)
    return ''.join(partes)


def papel(tsukuyomi=False):
    rnd = random.Random(7)
    W, H = 1920, 1080
    LX, LY, LR = 1390, 430, 270       # a lua
    PX, PY = 1288, 652                # o alto do poste (os pés da figura)
    FE = 1.3                          # tamanho da figura
    if tsukuyomi:
        ceu = (f'<radialGradient id="ceu" cx="{LX}" cy="{LY}" r="1500" gradientUnits="userSpaceOnUse">'
               '<stop offset="0" stop-color="#d8102c"/><stop offset=".35" stop-color="#9c0a1e"/>'
               '<stop offset="1" stop-color="#2a0308"/></radialGradient>')
        lua_cor, olho_cor, olho_op, sil, aro, aro_w = '#050304', '#b80d27', .5, '#030203', '#f4ecec', 2.2
        brilho_cor, brilho_op, estrelas_n, fio = '#ffffff', .18, 0, '#140204'
        nuvem_cor, nuvem_borda = '#050304', '#f4ecec'
    else:
        ceu = ('<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050306"/>'
               '<stop offset=".6" stop-color="#0d0508"/><stop offset="1" stop-color="#1a060b"/></linearGradient>')
        lua_cor, olho_cor, olho_op, sil, aro, aro_w = 'url(#lua)', '#190207', .84, '#030203', '#5a0c17', 1.6
        brilho_cor, brilho_op, estrelas_n, fio = '#ff2a40', .55, 140, '#030203'
        nuvem_cor, nuvem_borda = '#b80e2a', '#ece2e3'

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', '<defs>', ceu,
         f'<radialGradient id="lua" cx="{LX - LR * .3}" cy="{LY - LR * .3}" r="{LR * 1.35}" gradientUnits="userSpaceOnUse">'
         '<stop offset="0" stop-color="#ff6a58"/><stop offset=".45" stop-color="#dc1c32"/>'
         '<stop offset="1" stop-color="#600611"/></radialGradient>',
         f'<radialGradient id="halo" cx="{LX}" cy="{LY}" r="{LR * 2.6}" gradientUnits="userSpaceOnUse">'
         f'<stop offset="0" stop-color="{brilho_cor}" stop-opacity="{brilho_op}"/>'
         f'<stop offset=".4" stop-color="{brilho_cor}" stop-opacity="{brilho_op * .35:.3f}"/>'
         f'<stop offset="1" stop-color="{brilho_cor}" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="vinheta" cx=".42" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
         '<stop offset="1" stop-color="#000" stop-opacity=".7"/></radialGradient>',
         '<filter id="crateras" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".011"'
         ' numOctaves="4" seed="3"/><feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.4 1.25"/>'
         '<feComposite in2="SourceGraphic" operator="in"/></filter>',
         '<filter id="nevoa" x="-.3" y="-1" width="1.6" height="3"><feGaussianBlur stdDeviation="14"/></filter>',
         '<filter id="borra" x="-.5" y="-.5" width="2" height="2"><feGaussianBlur stdDeviation="1.3"/></filter>',
         '<filter id="grao" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".85"'
         ' numOctaves="1" seed="9"/><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .06 0"/>'
         '</filter>',
         f'<path id="corvo" d="{CORVO}"/>',
         f'<g id="pena"><path d="{PENA}"/><path d="{TALO}" fill="none"/></g>',
         '</defs>',
         f'<rect width="{W}" height="{H}" fill="url(#ceu)"/>']

    # estrelas (só no tema escuro), longe da lua
    for _ in range(estrelas_n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * .62)
        if math.hypot(x - LX, y - LY) < LR * 1.5:
            continue
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.5, 1.4):.1f}" fill="#f2dfe2" '
                 f'opacity="{rnd.uniform(.15, .7):.2f}"/>')

    # halo, lua, textura e o Mangekyō (no Tsukuyomi a lua é preta, o desenho vermelho e o aro branco)
    s.append(f'<circle cx="{LX}" cy="{LY}" r="{LR * 2.6}" fill="url(#halo)"/>')
    s.append(f'<circle cx="{LX}" cy="{LY}" r="{LR}" fill="{lua_cor}"/>')
    anel = '' if tsukuyomi else (f'<path d="M0 -1A1 1 0 1 1 0 1A1 1 0 1 1 0 -1ZM0 -{ANEL}A{ANEL} {ANEL} 0 1 0 0 {ANEL}'
                                 f'A{ANEL} {ANEL} 0 1 0 0 -{ANEL}Z" fill-rule="evenodd"/>')
    if not tsukuyomi:
        s.append(f'<circle cx="{LX}" cy="{LY}" r="{LR}" fill="#2a0208" filter="url(#crateras)" opacity=".4"/>')
    s.append(f'<g transform="translate({LX} {LY}) scale({LR})" fill="{olho_cor}" opacity="{olho_op}">'
             f'{anel}<path d="{caminho_laminas()}"/><circle r="{PUPILA}"/></g>')
    if tsukuyomi:
        s.append(f'<circle cx="{LX}" cy="{LY}" r="{LR + 3}" fill="none" stroke="#f4ecec" stroke-width="4"/>')

    # faixas de névoa escura atravessando a lua
    for cx, cy, rx, ry, op in [(1330, 610, 420, 22, .7), (1560, 655, 300, 16, .7), (1180, 300, 280, 10, .5),
                               (1650, 250, 240, 9, .45)]:
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#050204" opacity="{op}" filter="url(#nevoa)"/>')

    # corvos: um bando saindo da lua para o alto, à esquerda (x, y, tamanho, giro, abertura das asas)
    bando = [(1215, 330, .48, -62, 1), (1105, 268, .4, -58, .7), (1012, 222, .33, -66, 1), (930, 170, .27, -60, .8),
             (860, 140, .22, -70, 1), (800, 104, .17, -55, .7), (1180, 205, .3, -48, .85), (1080, 150, .23, -64, 1),
             (990, 96, .18, -58, .75), (1530, 300, .42, -38, .8), (1462, 520, .34, -75, 1), (1660, 180, .26, -30, .9),
             (1612, 430, .31, -52, .7), (700, 210, .15, -62, 1), (640, 160, .12, -58, .8), (1320, 160, .24, -50, 1)]
    for x, y, t, g, asa in bando:
        extra = f' stroke="{aro}" stroke-width="{1.2 / t:.1f}"' if tsukuyomi else ''
        s.append(f'<use href="#corvo" fill="{sil}"{extra} transform="translate({x} {y}) rotate({g}) '
                 f'scale({t * asa:.3f} {t:.3f}) translate(-100 -55)"/>')

    # nuvens da Akatsuki subindo atrás da vila (e uma no céu)
    s.append(nuvem(250, 600, .55, nuvem_cor, nuvem_borda, girar=-8, opacidade=.9))
    s.append(nuvem(170, 930, 1.35, nuvem_cor, nuvem_borda, girar=-4))
    s.append(nuvem(590, 968, .9, nuvem_cor, nuvem_borda, girar=3))
    s.append(nuvem(1745, 958, 1.0, nuvem_cor, nuvem_borda, girar=-2))

    # fios, poste, figura e telhados: primeiro com contorno, depois sem (os contornos de dentro somem)
    fios = (f'M{PX - 52} {PY + 30}Q{PX - 420} {PY + 150} -20 {PY + 60}M{PX - 52} {PY + 30}Q{PX - 360} {PY + 190} -20 {PY + 170}'
            f'M{PX + 52} {PY + 30}Q{PX + 330} {PY + 120} 1940 {PY + 40}M{PX + 52} {PY + 30}Q{PX + 300} {PY + 160} 1940 {PY + 150}'
            f'M{PX - 40} {PY + 62}Q{PX - 380} {PY + 200} -20 {PY + 230}M{PX + 40} {PY + 62}Q{PX + 320} {PY + 190} 1940 {PY + 230}')
    s.append(f'<path d="{fios}" fill="none" stroke="{fio}" stroke-width="1.6"/>')
    poste = (f'M{PX - 6} {PY}L{PX + 6} {PY}L{PX + 8} 1080L{PX - 8} 1080Z'
             f'M{PX - 56} {PY + 26}L{PX + 56} {PY + 26}L{PX + 56} {PY + 33}L{PX - 56} {PY + 33}Z'
             f'M{PX - 44} {PY + 58}L{PX + 44} {PY + 58}L{PX + 44} {PY + 64}L{PX - 44} {PY + 64}Z'
             + ''.join(f'M{PX + dx - 3} {PY + 18}L{PX + dx + 3} {PY + 18}L{PX + dx + 3} {PY + 27}L{PX + dx - 3} {PY + 27}Z'
                       for dx in (-50, -18, 18, 50)))
    figura = ''.join(f'<path d="{d}"/>' for d in FIGURA)
    vila = f'<path d="{poste}"/><path d="{telhados(rnd)}"/>'
    corpo = f'<g transform="translate({PX} {PY}) scale({FE})" stroke-width="{aro_w * 2 / FE:.2f}">{figura}</g>'
    s.append(f'<g fill="{sil}" stroke="{aro}" stroke-width="{aro_w * 2}" stroke-linejoin="round">{vila}{corpo}</g>')
    s.append(f'<g fill="{sil}">{vila}<g transform="translate({PX} {PY}) scale({FE})">{figura}</g></g>')

    # penas caindo (uma desfocada, mais perto)
    for x, y, t, g, borra in [(640, 380, .9, 28, 0), (420, 520, .75, -35, 0), (990, 770, 1.3, 58, 1),
                              (1760, 760, 1.0, -20, 0), (1840, 420, .65, 40, 0), (270, 330, .8, 70, 0),
                              (760, 640, .6, 15, 0)]:
        f = ' filter="url(#borra)"' if borra else ''
        s.append(f'<use href="#pena" fill="{sil}" stroke="{aro if tsukuyomi else "#6e1220"}" '
                 f'stroke-width="{1.3 / t:.1f}"{f} transform="translate({x} {y}) rotate({g}) scale({t}) translate(-15 -54)"/>')

    s.append(f'<rect width="{W}" height="{H}" fill="url(#vinheta)"/>')
    s.append(f'<rect width="{W}" height="{H}" filter="url(#grao)"/>')
    s.append('</svg>')
    return '\n'.join(s) + '\n'


def grava(nome, texto):
    with open(os.path.join(SAIDA, nome), 'w', encoding='utf-8', newline='\n') as f:
        f.write(texto)


if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    grava('sharingan.svg', icone())
    grava('papel-itachi.svg', papel())
    grava('papel-tsukuyomi.svg', papel(tsukuyomi=True))
    arte, htm = ansi(raster(OLHO))
    grava('itachi.ans', arte)
    arte_t, htm_t = ansi(raster(OLHO_TSUKUYOMI))
    grava('tsukuyomi.ans', arte_t)
    # ícone do Windows: o olho encostando nas bordas, fundo transparente; uma grade de 768 serve a todos os tamanhos
    grade = grade_rgba(768, raio=0.98)
    with open(os.path.join(SAIDA, 'kali-itachi.ico'), 'wb') as f:
        f.write(ico([(t, png(reduz(grade, t))) for t in (256, 128, 64, 48, 32, 24, 16)]))
    # foto do usuário: quadrada, fundo escuro, o olho com folga (o menu e o login cortam em círculo)
    with open(os.path.join(SAIDA, 'foto-itachi.png'), 'wb') as f:
        f.write(png(reduz(grade_rgba(512, raio=0.78, fundo=(12, 10, 13)), 256)))
    if PREVIA:
        grava('previa-arte.html', "<!doctype html><meta charset='utf-8'><style>body{margin:0}div{display:inline-block;"
              "padding:24px;line-height:0;vertical-align:top}i{display:inline-block;width:10px;height:20px}</style>"
              f"<div style='background:#0c0a0d'>{htm}</div><div style='background:#a10e22'>{htm_t}</div>"
              "<div style='background:#0c0a0d'><img src='foto-itachi.png'> <img src='kali-itachi.ico'></div>")
    print('ok:', ', '.join(['sharingan.svg', 'papel-itachi.svg', 'papel-tsukuyomi.svg', 'itachi.ans', 'tsukuyomi.ans',
                            'kali-itachi.ico', 'foto-itachi.png'] + (['previa-arte.html'] if PREVIA else [])))
