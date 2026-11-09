"""Cópia carmim de um tema do Kali: toda cor azul dos arquivos de texto vira vermelho carmim com o mesmo brilho; o
resto (cinzas, branco, preto, verdes...) fica como está. Não mexe no tema original.

Uso: python3 -I recolorir.py tema   <pasta do tema base> <pasta nova> <nome novo>
         cópia inteira de um tema GTK/xfwm4 (ex.: /usr/share/themes/Kali-Dark), com CSS, gtkrc, themerc, SVG e XPM
         recoloridos; se o CSS do GTK 3 estiver dentro de um gtk.gresource, ele é extraído (comando gresource)
     python3 -I recolorir.py icones <pasta do tema base> <pasta nova> <nome novo>
         só as pastas (contexto Places) de um tema de ícones, em SVG; o resto vem do tema base (Inherits)
     python3 -I recolorir.py cor <#rrggbb>      mostra a cor nova (para conferir)
"""
import colorsys
import os
import re
import shutil
import subprocess
import sys

MATIZ = 352 / 360          # carmim
AZUL = (185 / 360, 262 / 360)
TEXTO = {'.css', '.scss', '.svg', '.xpm', '.rc', '.xml', '.theme_rc'}
NOMES_TEXTO = {'gtkrc', 'themerc', 'gtkrc-2.0', 'gtkrc.hc'}
HEX = re.compile(r'(?<![0-9A-Za-z_&])#([0-9A-Fa-f]{8}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})(?![0-9A-Za-z_-])')
RGB = re.compile(r'\brgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*(,\s*[\d.]+%?\s*)?\)')


def nova_cor(r, g, b):
    """(r, g, b) 0-255 -> a mesma cor em carmim, se for azul; senão, None."""
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if not (AZUL[0] <= h <= AZUL[1] and s >= 0.2 and v >= 0.08):
        return None
    r2, g2, b2 = colorsys.hsv_to_rgb(MATIZ, min(1.0, s * 1.02), v * 0.92)
    return round(r2 * 255), round(g2 * 255), round(b2 * 255)


def em_declaracao(texto, i):
    """No CSS, só troca cor dentro de uma declaração (cor: ...;), nunca num seletor #nome."""
    antes = texto[max(0, i - 2000):i]
    linha = antes[antes.rfind('\n') + 1:]
    if linha.lstrip().startswith('@define-color'):
        return True
    a, f, p = antes.rfind('{'), antes.rfind('}'), antes.rfind(';')
    inicio = max(a, p)
    if inicio < 0 or f > inicio:
        return False
    return ':' in antes[inicio + 1:]


def recolorir_texto(texto, css=False):
    trocas = 0

    def troca_hex(m):
        nonlocal trocas
        if css and not em_declaracao(texto, m.start()):
            return m.group(0)
        h = m.group(1)
        curto = len(h) == 3
        cheio = ''.join(c * 2 for c in h) if curto else h
        r, g, b = int(cheio[0:2], 16), int(cheio[2:4], 16), int(cheio[4:6], 16)
        n = nova_cor(r, g, b)
        if not n:
            return m.group(0)
        trocas += 1
        novo = '%02x%02x%02x' % n
        if h.isupper():
            novo = novo.upper()
        return '#' + novo + (cheio[6:8] if len(cheio) == 8 else '')

    def troca_rgb(m):
        nonlocal trocas
        r, g, b = (int(m.group(k)) for k in (1, 2, 3))
        if max(r, g, b) > 255:
            return m.group(0)
        n = nova_cor(r, g, b)
        if not n:
            return m.group(0)
        trocas += 1
        alfa = m.group(4) or ''
        return f"{'rgba' if alfa else 'rgb'}({n[0]}, {n[1]}, {n[2]}{alfa})"

    texto = HEX.sub(troca_hex, texto)
    texto = RGB.sub(troca_rgb, texto)
    return texto, trocas


def eh_texto(caminho):
    nome = os.path.basename(caminho)
    return os.path.splitext(nome)[1].lower() in TEXTO or nome in NOMES_TEXTO


def recolorir_arquivo(caminho):
    with open(caminho, 'rb') as f:
        dados = f.read()
    if b'\0' in dados:
        return 0
    try:
        texto = dados.decode('utf-8')
    except UnicodeDecodeError:
        texto = dados.decode('latin-1')
    novo, trocas = recolorir_texto(texto, css=caminho.endswith(('.css', '.scss')))
    if trocas:
        with open(caminho, 'w', encoding='utf-8', newline='') as f:
            f.write(novo)
    return trocas


def extrair_gresource(pasta_gtk):
    """GTK 3 com o CSS dentro do gtk.gresource: extrai para arquivos soltos (o gtk.css passa a ser o de verdade)."""
    gres = os.path.join(pasta_gtk, 'gtk.gresource')
    css = os.path.join(pasta_gtk, 'gtk.css')
    if not os.path.isfile(gres) or not os.path.isfile(css):
        return 0
    with open(css, encoding='utf-8', errors='replace') as f:
        principal = f.read()
    m = re.search(r'resource://(/[^"\')]+)/gtk(-dark)?\.css', principal)
    if not m or not shutil.which('gresource'):
        return 0
    prefixo = m.group(1)
    nomes = subprocess.run(['gresource', 'list', gres], capture_output=True, text=True).stdout.split()
    n = 0
    for nome in nomes:
        if not nome.startswith(prefixo + '/'):
            continue
        destino = os.path.join(pasta_gtk, nome[len(prefixo) + 1:])
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        dados = subprocess.run(['gresource', 'extract', gres, nome], capture_output=True).stdout
        if destino.endswith('.css'):     # endereços resource:// do mesmo prefixo viram relativos
            dados = dados.replace(f'resource://{prefixo}/'.encode(), b'')
        with open(destino, 'wb') as f:
            f.write(dados)
        n += 1
    return n


def ler_index(caminho):
    """index.theme -> [(seção, [(chave, valor)])] na ordem do arquivo."""
    secoes, atual = [], None
    with open(caminho, encoding='utf-8', errors='replace') as f:
        for linha in f:
            linha = linha.rstrip('\n')
            t = linha.strip()
            if t.startswith('[') and t.endswith(']'):
                atual = (t[1:-1], [])
                secoes.append(atual)
            elif atual is not None and '=' in t and not t.startswith('#'):
                k, v = t.split('=', 1)
                atual[1].append((k.strip(), v.strip()))
    return secoes


def valor(secao, chave, padrao=''):
    for k, v in secao[1]:
        if k == chave:
            return v
    return padrao


def copia(base, novo):
    """Cópia que segue os atalhos (gtk-dark.css -> gtk.css vira arquivo); só os atalhos quebrados ficam de fora.
    (O shutil.copytree com ignore_dangling_symlinks também descarta atalhos relativos que funcionam.)"""
    for raiz, _, nomes in os.walk(base, followlinks=True):
        rel = os.path.relpath(raiz, base)
        destino = novo if rel == '.' else os.path.join(novo, rel)
        os.makedirs(destino, exist_ok=True)
        for n in nomes:
            origem = os.path.join(raiz, n)
            if os.path.exists(origem):
                shutil.copy2(origem, os.path.join(destino, n))


def tema(base, novo, nome):
    if os.path.exists(novo):
        shutil.rmtree(novo)
    copia(base, novo)
    extraidos = sum(extrair_gresource(os.path.join(novo, d)) for d in ('gtk-3.0', 'gtk-4.0'))
    arquivos = trocas = 0
    for raiz, _, nomes in os.walk(novo):
        for n in nomes:
            c = os.path.join(raiz, n)
            if eh_texto(c):
                t = recolorir_arquivo(c)
                arquivos += bool(t)
                trocas += t
    idx = os.path.join(novo, 'index.theme')
    if os.path.isfile(idx):
        with open(idx, encoding='utf-8', errors='replace') as f:
            texto = f.read()
        for chave in ('Name', 'GtkTheme', 'MetacityTheme'):
            texto = re.sub(rf'^{chave}=.*$', f'{chave}={nome}', texto, flags=re.M)
        with open(idx, 'w', encoding='utf-8') as f:
            f.write(texto)
    # toque do tema: linha carmim embaixo do painel do XFCE
    for n in ('gtk.css', 'gtk-dark.css'):
        css = os.path.join(novo, 'gtk-3.0', n)
        if os.path.isfile(css):
            with open(css, 'a', encoding='utf-8') as f:
                f.write('\n/* Itachi */\n.xfce4-panel.background { border-bottom: 1px solid rgba(200, 16, 46, 0.55); }\n')
    print(f'tema {nome}: {trocas} cores trocadas em {arquivos} arquivos'
          + (f' ({extraidos} arquivos tirados do gtk.gresource)' if extraidos else ''))
    return trocas


def icones(base, novo, nome):
    idx = os.path.join(base, 'index.theme')
    if not os.path.isfile(idx):
        sys.exit(f'sem {idx}')
    secoes = ler_index(idx)
    cab = next((s for s in secoes if s[0] == 'Icon Theme'), None)
    if not cab:
        sys.exit(f'{idx} sem [Icon Theme]')
    contexto = {s[0]: valor(s, 'Context').lower() for s in secoes}
    escolhidas = {'Directories': [], 'ScaledDirectories': []}
    if os.path.exists(novo):
        shutil.rmtree(novo)
    os.makedirs(novo)
    copiados = trocas = 0
    for lista in escolhidas:
        for d in [x.strip() for x in valor(cab, lista).split(',') if x.strip()]:
            origem = os.path.join(base, d)
            if contexto.get(d) != 'places' or not os.path.isdir(origem):
                continue
            real_dir = os.path.realpath(origem)
            destino = os.path.join(novo, d)
            os.makedirs(destino, exist_ok=True)
            n_dir = 0
            for n in sorted(os.listdir(origem)):
                if not n.endswith('.svg'):
                    continue
                c = os.path.join(origem, n)
                alvo = os.path.realpath(c)
                if not os.path.isfile(alvo):
                    continue
                if os.path.islink(c) and os.path.dirname(alvo) == real_dir:
                    os.symlink(os.path.basename(alvo), os.path.join(destino, n))   # atalho para um vizinho
                    continue
                with open(alvo, 'rb') as f:
                    dados = f.read()
                texto = dados.decode('utf-8', errors='replace')
                novo_texto, t = recolorir_texto(texto)
                with open(os.path.join(destino, n), 'w', encoding='utf-8', newline='') as f:
                    f.write(novo_texto)
                trocas += t
                copiados += 1
                n_dir += 1
            if n_dir or os.listdir(destino):
                escolhidas[lista].append(d)
    with open(os.path.join(novo, 'index.theme'), 'w', encoding='utf-8') as f:
        f.write(f'[Icon Theme]\nName={nome}\nComment=Pastas carmim (tema Itachi) sobre o {os.path.basename(base)}\n'
                f'Inherits={os.path.basename(os.path.realpath(base))}\n')
        for lista, dirs in escolhidas.items():
            if dirs:
                f.write(f'{lista}={",".join(dirs)}\n')
        for s in secoes:
            if s[0] in escolhidas['Directories'] or s[0] in escolhidas['ScaledDirectories']:
                f.write(f'\n[{s[0]}]\n' + ''.join(f'{k}={v}\n' for k, v in s[1]))
    print(f'ícones {nome}: {copiados} pastas desenhadas, {trocas} cores trocadas, '
          f'{len(escolhidas["Directories"]) + len(escolhidas["ScaledDirectories"])} tamanhos')
    return trocas


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'cor':
        h = sys.argv[2].lstrip('#')
        n = nova_cor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        print('#%02x%02x%02x' % n if n else 'não é azul: fica igual')
    elif len(sys.argv) == 5 and sys.argv[1] in ('tema', 'icones'):
        modo, base, novo, nome = sys.argv[1:]
        if not os.path.isdir(base):
            sys.exit(f'não achei {base}')
        if os.path.realpath(base) == os.path.realpath(novo):
            sys.exit('a pasta nova não pode ser a base')
        feitas = (tema if modo == 'tema' else icones)(base, novo, nome)
        sys.exit(0 if feitas else 3)        # 3: nada azul para trocar (o tema base não tem azul)
    else:
        sys.exit(__doc__)
