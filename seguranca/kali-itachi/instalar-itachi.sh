#!/bin/bash
# Tema Itachi para o Kali (XFCE + QTerminal + zsh). Só visual: cores do terminal, prompt, papel de parede, janelas,
# pastas, painel e tela de login. Roda DENTRO do Kali, como o seu usuário (sem sudo na frente), num terminal aberto
# pelo menu do Kali; pede a senha do sudo só para as partes do sistema. Passo a passo no README.md desta pasta.
#
# Uso: bash instalar-itachi.sh <passo>
#   terminal   cores do QTerminal (usuário e root)       prompt   prompt, o olho, tsukuyomi, corvos, genjutsu e tema
#   papel      papel de parede (papel tsukuyomi: o invertido)
#   tema       janelas, botões e seleção em vermelho      icones   pastas vermelhas
#   painel     painel escuro e o Sharingan no menu        foto     sua foto de usuário: o Sharingan
#   login      tela de login (LightDM e xrdp)             estado   mostra o que está aplicado
#   tudo       todos os passos acima, nessa ordem
#   desfazer   volta tudo como estava antes do tema e apaga os arquivos dele
# O que estava antes fica em ~/.config/itachi-tema (XFCE e QTerminal) e em cópias .antes-itachi dos arquivos.
# shellcheck disable=SC2088  # "~/.zshrc" nas mensagens é texto para ler, não caminho
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
R=${ITACHI_RAIZ:-}                  # só para teste: outra pasta no lugar de / (e sem sudo)
SUDO=sudo; [ -n "$R" ] && SUDO=
NOME=Kali-Itachi
TEMA_DIR=/usr/local/share/itachi    # itachi.zsh, os dois olhos (.ans) e sharingan.svg
PAPEL_DIR=/usr/share/backgrounds/itachi
CFG=${XDG_CONFIG_HOME:-$HOME/.config}
ESTADO=$CFG/itachi-tema
XF_ANTES=$ESTADO/xfconf.tsv         # canal, propriedade, S (tinha valor) ou N (não existia), valor
QT_ANTES=$ESTADO/qterminal.tsv      # usuario|root, esquema de cores de antes
QINI=$CFG/qterminal.org/qterminal.ini
RQINI=$R/root/.config/qterminal.org/qterminal.ini

v=$'\e[1;38;2;255;69;90m' c=$'\e[38;2;141;127;133m' z=$'\e[0m'
passo() { printf '\n%s◉ %s%s\n' "$v" "$*" "$z"; }
ok() { printf '  %s✔%s %s\n' "$v" "$z" "$*"; }
aviso() { printf '  %s!%s %s\n' "$v" "$z" "$*"; }
info() { printf '  %s%s%s\n' "$c" "$*" "$z"; }

if [ "$(id -u)" -eq 0 ] && [ -z "$R" ]; then
  echo "Rode como o seu usuário, sem sudo na frente: bash $0 ${1:-tudo}"; exit 1
fi
for f in Itachi.colorscheme ItachiRoot.colorscheme Tsukuyomi.colorscheme itachi.zsh tema.zsh itachi.ans tsukuyomi.ans \
         corvos genjutsu sharingan.svg foto-itachi.png papel-itachi.svg papel-tsukuyomi.svg recolorir.py; do
  [ -f "$AQUI/$f" ] || { echo "falta $AQUI/$f (rode o script de dentro da pasta do tema)"; exit 1; }
done
mkdir -p "$ESTADO" && touch "$XF_ANTES" "$QT_ANTES" || exit 1
# com a Máscara escolhida pelo comando tema, um passo deixaria metade em vermelho e metade em verde
case ${1:-} in
  ''|estado|desfazer) ;;
  *) if [ -e "$ESTADO/xfconf-itachi.tsv" ] || grep -qx matrix "$HOME/.kali-tema" 2>/dev/null; then
       aviso "o tema matrix está ativo (comando tema): rode  tema itachi  e depois este passo de novo"; exit 1
     fi ;;
esac

tem_xfce() { command -v xfconf-query >/dev/null && xfconf-query -c xsettings -l >/dev/null 2>&1; }
precisa_xfce() {
  tem_xfce && return 0
  aviso "este passo precisa da sessão do XFCE: rode no terminal aberto pelo menu do Kali"; return 1
}
precisa_sudo() {
  [ -z "$SUDO" ] && return 0
  $SUDO -v && return 0
  aviso "sem a senha do sudo este passo não roda"; return 1
}

# ---------------------------------------------------------------- funções que também rodam como root (como_root)
ini_define() {   # arquivo chave valor: "chave=valor" na seção [General] do qterminal.ini (cria o arquivo se faltar)
  local I=$1 k=$2 val=$3
  mkdir -p "$(dirname "$I")" || return 1
  [ -s "$I" ] || printf '[General]\n' > "$I"
  grep -q '^\[General\]' "$I" || sed -i '1i [General]' "$I"
  if grep -q "^$k=" "$I"; then sed -i "s|^$k=.*|$k=$val|" "$I"; else sed -i "/^\[General\]/a $k=$val" "$I"; fi
}
conf_define() {  # arquivo seção chave valor: troca ou acrescenta "chave=valor" na [seção] (cópia .antes-itachi antes)
  local A=$1 S=$2 k=$3 val=$4
  [ -f "$A" ] || return 1
  if [ ! -e "$A.antes-itachi" ] && [ ! -L "$A.antes-itachi" ]; then
    cp -P -p "$A" "$A.antes-itachi"         # se for atalho para o arquivo do pacote, guarda o próprio atalho
  fi
  # atalho (o Kali aponta o do LightDM para /usr/share/kali-themes): vira arquivo próprio; o do pacote fica intacto
  [ -L "$A" ] && cp --remove-destination "$(readlink -f "$A")" "$A"
  awk -v s="[$S]" -v k="$k" -v val="$val" '
    function poe() { if (!feito) { print k "=" val; feito = 1 } }
    { t = $0; gsub(/^[ \t]+|[ \t]+$/, "", t) }
    t ~ /^\[/ { if (dentro) poe(); dentro = (t == s); print; next }
    dentro && t ~ ("^" k "[ \t]*=") { poe(); next }
    { print }
    END { if (dentro) poe(); else if (!feito) { print ""; print s; print k "=" val } }
  ' "$A" > "$A.itachi-novo" && cat "$A.itachi-novo" > "$A"
  rm -f "$A.itachi-novo"
}
restaura() {     # arquivo: volta a cópia .antes-itachi (ou o atalho de antes)
  if [ -L "$1.antes-itachi" ]; then mv -f "$1.antes-itachi" "$1"
  elif [ -f "$1.antes-itachi" ]; then cat "$1.antes-itachi" > "$1" && rm -f "$1.antes-itachi"; fi
}
zshrc_poe() {    # .zshrc [modelo]: pausa o bloco da Máscara verde e põe no fim o bloco que lê o tema.zsh (ele carrega
                 # o itachi.zsh ou, depois do "tema matrix", o mascara.zsh)
  local Z=$1
  if [ ! -f "$Z" ]; then
    { [ -n "${2:-}" ] && [ -f "$2" ] && cp "$2" "$Z"; } || { echo "  ! $Z não existe"; return 1; }
  fi
  [ -e "$Z.antes-itachi" ] || cp -p "$Z" "$Z.antes-itachi"
  sed -i '/^# >>> mascara verde/,/^# <<< mascara verde/ s/^/#itachi# /; /^# >>> itachi >>>/,/^# <<< itachi <<</d' "$Z"
  printf '%s\n' '# >>> itachi >>>' \
    '[[ -r /usr/local/share/itachi/tema.zsh ]] && source /usr/local/share/itachi/tema.zsh' '# <<< itachi <<<' >> "$Z"
}
zshrc_tira() {   # .zshrc: tira o bloco do Itachi e volta a Máscara verde, se estava pausada
  [ -f "$1" ] || return 0
  sed -i '/^# >>> itachi >>>/,/^# <<< itachi <<</d; s/^#itachi# //' "$1"
}
como_root() { $SUDO bash -c "$(declare -f ini_define conf_define restaura zshrc_poe zshrc_tira); \"\$@\"" _ "$@"; }
instala() {      # modo pasta arquivos...: copia como root
  local modo=$1 dest=$2; shift 2
  $SUDO install -d -m 0755 "$dest" && $SUDO install -m "$modo" "$@" "$dest/"
}

# ---------------------------------------------------------------- XFCE (xfconf), com o valor de antes guardado
# (números com ponto decimal mesmo com o Kali em português: C.UTF-8)
xf_le() { LC_ALL=C.UTF-8 xfconf-query -c "$1" -p "$2" 2>/dev/null; }
xf_guarda() {    # canal propriedade: anota o valor de antes (só na primeira vez); S texto, A lista de números, N não havia
  awk -F'\t' -v c="$1" -v p="$2" '$1 == c && $2 == p { a = 1 } END { exit !a }' "$XF_ANTES" && return 0
  local val
  if val=$(xf_le "$1" "$2"); then
    if [[ $val == "Value is an array"* ]]; then
      printf '%s\t%s\tA\t%s\n' "$1" "$2" "$(printf '%s\n' "$val" | tail -n +3 | tr '\n' ' ' | sed 's/ *$//')" >> "$XF_ANTES"
    else
      printf '%s\t%s\tS\t%s\n' "$1" "$2" "$val" >> "$XF_ANTES"
    fi
  else
    printf '%s\t%s\tN\t\n' "$1" "$2" >> "$XF_ANTES"
  fi
}
xf_numeros() {   # canal propriedade números...: grava uma lista de números (cores RGBA do painel)
  local canal=$1 prop=$2 x; local -a a=()
  shift 2
  for x in "$@"; do a+=(-t double -s "$x"); done
  LC_ALL=C.UTF-8 xfconf-query -c "$canal" -p "$prop" -n "${a[@]}"
}
xf_lista() { xf_guarda "$1" "$2"; xf_numeros "$@"; }
xf_define() {    # canal propriedade tipo valor
  xf_guarda "$1" "$2"
  if xfconf-query -c "$1" -p "$2" >/dev/null 2>&1; then
    xfconf-query -c "$1" -p "$2" -s "$4"
  else
    xfconf-query -c "$1" -p "$2" -n -t "$3" -s "$4"
  fi
}
xf_antes() { awk -F'\t' -v c="$1" -v p="$2" '$1 == c && $2 == p && $3 == "S" { print $4 }' "$XF_ANTES"; }
qt_guarda() { awk -F'\t' -v q="$1" '$1 == q { a = 1 } END { exit !a }' "$QT_ANTES" || printf '%s\t%s\n' "$1" "$2" >> "$QT_ANTES"; }
acha() {         # themes|icons nome -> pasta do tema
  local d
  for d in "$HOME/.local/share/$1/$2" "$HOME/.$1/$2" "$R/usr/share/$1/$2"; do
    [ -d "$d" ] && { echo "$d"; return 0; }
  done
  return 1
}
para_png() {     # svg png largura altura: pelo mesmo leitor de SVG que o XFCE usa (GdkPixbuf), ou rsvg-convert
  python3 -I - "$@" 2>/dev/null <<'EOF' && return 0
import sys, gi
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import GdkPixbuf
GdkPixbuf.Pixbuf.new_from_file_at_scale(sys.argv[1], int(sys.argv[3]), int(sys.argv[4]), False).savev(sys.argv[2], 'png', [], [])
EOF
  command -v rsvg-convert >/dev/null && rsvg-convert -w "$3" -h "$4" -o "$2" "$1" 2>/dev/null
}

# ---------------------------------------------------------------- os passos
passo_terminal() {
  passo "Passo 3 — Cores do terminal (QTerminal)"
  precisa_sudo || return 1
  local d achou=0
  for d in qtermwidget6 qtermwidget5; do
    [ -d "$R/usr/share/$d/color-schemes" ] || continue
    instala 0644 "$R/usr/share/$d/color-schemes" "$AQUI/Itachi.colorscheme" "$AQUI/ItachiRoot.colorscheme" \
      "$AQUI/Tsukuyomi.colorscheme" || return 1
    ok "esquemas Itachi, ItachiRoot e Tsukuyomi em /usr/share/$d/color-schemes"
    achou=1
  done
  [ $achou = 1 ] || { aviso "não achei o QTerminal (/usr/share/qtermwidget6): sudo apt install qterminal"; return 1; }
  qt_guarda usuario "$(sed -n 's/^colorScheme=//p' "$QINI" 2>/dev/null | head -n 1)"
  ini_define "$QINI" colorScheme Itachi && ok "seu terminal: Itachi"
  qt_guarda root "$($SUDO sed -n 's/^colorScheme=//p' "$RQINI" 2>/dev/null | head -n 1)"
  como_root ini_define "$RQINI" colorScheme ItachiRoot && ok "terminal do root: ItachiRoot (fundo mais vermelho)"
  rm -f "$HOME/.itachi-tsukuyomi"; $SUDO rm -f "$R/root/.itachi-tsukuyomi"      # sai do modo tsukuyomi, se estava
  $SUDO rm -f "$R/root/.kali-tema"                                              # e o root sai do tema matrix
  info "vale nas abas e janelas novas do QTerminal (Ctrl+Shift+T abre uma aba)"
}

passo_prompt() {
  passo "Passo 4 — Prompt, o Sharingan ao abrir o terminal, tsukuyomi, corvos, genjutsu e tema"
  precisa_sudo || return 1
  instala 0644 "$R$TEMA_DIR" "$AQUI/itachi.zsh" "$AQUI/tema.zsh" "$AQUI/itachi.ans" "$AQUI/tsukuyomi.ans" \
    "$AQUI/sharingan.svg" || return 1
  ok "itachi.zsh, tema.zsh, itachi.ans, tsukuyomi.ans e sharingan.svg em $TEMA_DIR"
  instala 0755 "$R/usr/local/bin" "$AQUI/corvos" "$AQUI/genjutsu" || return 1
  ok "corvos e genjutsu em /usr/local/bin"
  python3 -I -c "import ast, sys; [ast.parse(open(a, encoding='utf-8').read()) for a in sys.argv[1:]]" \
    "$R/usr/local/bin/corvos" "$R/usr/local/bin/genjutsu" && ok "sintaxe do corvos e do genjutsu: ok"
  if zshrc_poe "$HOME/.zshrc" "$R/etc/skel/.zshrc"; then
    ok "~/.zshrc lê o tema.zsh$(grep -q '^#itachi# ' "$HOME/.zshrc" && echo ' (a Máscara verde ficou pausada)')"
  fi
  como_root zshrc_poe "$R/root/.zshrc" "$R/etc/skel/.zshrc" && ok "/root/.zshrc lê o tema.zsh"
  if command -v zsh >/dev/null; then
    zsh -n "$R$TEMA_DIR/itachi.zsh" && zsh -n "$R$TEMA_DIR/tema.zsh" && ok "sintaxe do itachi.zsh e do tema.zsh: ok"
  fi
  info "abra um terminal novo para ver (ou rode: exec zsh): o resultado de cada comando chega com os corvos"
  info "experimente também: tsukuyomi  e  corvos   (genjutsu desliga e liga os corvos nos resultados)"
  if [ -r "$R/usr/local/share/mascara/mascara.zsh" ]; then
    info "e  tema matrix  troca para a Máscara verde na hora (tema itachi volta)"
  fi
}

passo_papel() {
  local qual=${1:-itachi} n arq tmp p telas=0
  case $qual in itachi|tsukuyomi) ;; *) aviso "use: papel itachi  ou  papel tsukuyomi"; return 1 ;; esac
  passo "Passo 5 — Papel de parede ($qual)"
  precisa_xfce && precisa_sudo || return 1
  info "desenhando as imagens (alguns segundos)"
  tmp=$(mktemp -d)
  for n in itachi tsukuyomi; do
    if para_png "$AQUI/papel-$n.svg" "$tmp/papel-$n.png" 2560 1440; then arq=$tmp/papel-$n.png
    else arq=$AQUI/papel-$n.svg; fi
    instala 0644 "$R$PAPEL_DIR" "$arq" || { rm -rf "$tmp"; return 1; }
  done
  rm -rf "$tmp"
  arq=$PAPEL_DIR/papel-$qual.png
  [ -f "$R$arq" ] || arq=$PAPEL_DIR/papel-$qual.svg
  ok "imagens em $PAPEL_DIR ($(cd "$R$PAPEL_DIR" && echo *))"
  for p in $(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep '/last-image$'); do
    xf_define xfce4-desktop "$p" string "$arq" && telas=$((telas + 1))
  done
  if [ $telas -gt 0 ]; then
    ok "papel de parede: $arq ($telas tela(s) e área(s) de trabalho)"
  else
    aviso "o XFCE ainda não tem papel salvo: botão direito na área de trabalho > Configurações da área de trabalho > $arq"
  fi
}

passo_tema() {
  passo "Passo 6 — Janelas, botões e seleção em vermelho"
  precisa_xfce || return 1
  local base dir tmp r oficial=Kali-Red-Dark
  base=$(xf_le xsettings /Net/ThemeName)
  [ "$base" = "$NOME" ] && base=$(xf_antes xsettings /Net/ThemeName)
  base=${base:-Kali-Dark}
  [[ $base == *-xHiDPI ]] && oficial=Kali-Red-Dark-xHiDPI      # tela de alta resolução: a versão grande
  # o Kali já traz o tema escuro em vermelho (pacote kali-themes): é o mais caprichado, com os botões das janelas
  if dir=$(acha themes "$oficial"); then
    xf_define xsettings /Net/ThemeName string "$oficial" && ok "aparência (GTK): $oficial, o vermelho oficial do Kali"
    if [ -d "$dir/xfwm4" ]; then
      xf_define xfwm4 /general/theme string "$oficial" && ok "bordas e botões das janelas (xfwm4): $oficial"
    fi
    return 0
  fi
  # Kali antigo, sem o Kali-Red-Dark: cópia carmim do tema atual
  info "sem o $oficial neste Kali: faço uma cópia carmim do $base"
  precisa_sudo || return 1
  dir=$(acha themes "$base") || { aviso "não achei o tema $base"; return 1; }
  info "base: $base ($dir)"
  tmp=$(mktemp -d)
  python3 -I "$AQUI/recolorir.py" tema "$dir" "$tmp/$NOME" "$NOME" | sed 's/^/  /'; r=${PIPESTATUS[0]}
  case $r in
    0) ;;
    3) aviso "o tema $base não tem azul para trocar: a cópia fica igual a ele" ;;
    *) aviso "o recolorir.py deu erro ($r)"; rm -rf "$tmp"; return 1 ;;
  esac
  $SUDO rm -rf "$R/usr/share/themes/$NOME"
  $SUDO cp -r "$tmp/$NOME" "$R/usr/share/themes/$NOME" && $SUDO chmod -R u=rwX,go=rX "$R/usr/share/themes/$NOME"
  rm -rf "$tmp"
  [ -f "$R/usr/share/themes/$NOME/index.theme" ] || { aviso "a cópia do tema não foi para /usr/share/themes"; return 1; }
  ok "tema $NOME em /usr/share/themes"
  xf_define xsettings /Net/ThemeName string "$NOME" && ok "aparência (GTK): $NOME"
  if [ -d "$R/usr/share/themes/$NOME/xfwm4" ]; then
    xf_define xfwm4 /general/theme string "$NOME" && ok "bordas das janelas (xfwm4): $NOME"
  fi
  if [ -d "$R/usr/share/themes/$NOME/xfce-notify-4.0" ]; then
    xf_define xfce4-notifyd /theme string "$NOME" && ok "notificações: $NOME"
  fi
}

passo_icones() {
  passo "Passo 7 — Pastas em vermelho"
  precisa_xfce || return 1
  local base dir tmp r
  base=$(xf_le xsettings /Net/IconThemeName)
  [ "$base" = "$NOME" ] && base=$(xf_antes xsettings /Net/IconThemeName)
  base=${base:-Flat-Remix-Blue-Dark}
  # o Kali já traz os ícones Flat Remix em vermelho (pacote kali-themes-common)
  if dir=$(acha icons Flat-Remix-Red-Dark); then
    xf_define xsettings /Net/IconThemeName string Flat-Remix-Red-Dark && ok "ícones: Flat-Remix-Red-Dark, as pastas vermelhas oficiais do Kali"
    return 0
  fi
  info "sem o Flat-Remix-Red-Dark neste Kali: faço uma cópia carmim das pastas do $base"
  precisa_sudo || return 1
  dir=$(acha icons "$base") || { aviso "não achei os ícones $base"; return 1; }
  info "base: $base ($dir)"
  tmp=$(mktemp -d)
  python3 -I "$AQUI/recolorir.py" icones "$dir" "$tmp/$NOME" "$NOME" | sed 's/^/  /'; r=${PIPESTATUS[0]}
  case $r in
    0) ;;
    3) aviso "as pastas do $base não são azuis: nada a trocar"; rm -rf "$tmp"; return 0 ;;
    *) aviso "o recolorir.py deu erro ($r)"; rm -rf "$tmp"; return 1 ;;
  esac
  $SUDO rm -rf "$R/usr/share/icons/$NOME"
  $SUDO cp -r "$tmp/$NOME" "$R/usr/share/icons/$NOME" && $SUDO chmod -R u=rwX,go=rX "$R/usr/share/icons/$NOME"
  rm -rf "$tmp"
  [ -f "$R/usr/share/icons/$NOME/index.theme" ] || { aviso "a cópia dos ícones não foi para /usr/share/icons"; return 1; }
  command -v gtk-update-icon-cache >/dev/null && $SUDO gtk-update-icon-cache -q -t -f "$R/usr/share/icons/$NOME" 2>/dev/null
  ok "ícones $NOME em /usr/share/icons (os que não são pastas vêm do $base)"
  xf_define xsettings /Net/IconThemeName string "$NOME" && ok "ícones: $NOME"
}

passo_painel() {
  passo "Passo 8 — Painel escuro e o Sharingan no botão do menu"
  precisa_xfce || return 1
  if [ ! -f "$R$TEMA_DIR/sharingan.svg" ]; then
    { precisa_sudo && instala 0644 "$R$TEMA_DIR" "$AQUI/sharingan.svg"; } || return 1
  fi
  local id p n=0 m=0 g=0 f
  for id in $(xf_le xfce4-panel /panels | grep -E '^[0-9]+$'); do
    xf_define xfce4-panel "/panels/panel-$id/background-style" int 1
    xf_lista xfce4-panel "/panels/panel-$id/background-rgba" 0.047 0.039 0.051 0.94 && n=$((n + 1))
  done
  if [ $n -gt 0 ]; then ok "fundo quase preto em $n painel(is)"; else aviso "não achei os painéis do XFCE"; fi
  for p in $(xfconf-query -c xfce4-panel -l -v 2>/dev/null | awk '$2 == "whiskermenu" || $2 == "applicationsmenu" { print $1 }'); do
    xf_define xfce4-panel "$p/button-icon" string "$TEMA_DIR/sharingan.svg" && m=$((m + 1))
  done
  # gráfico da CPU do painel do Kali: de azul e ciano para sangue e brasa
  for p in $(xfconf-query -c xfce4-panel -l -v 2>/dev/null | awk '$2 == "cpugraph" { print $1 }'); do
    xf_lista xfce4-panel "$p/foreground-1" 0.545 0.039 0.102 1 &&
      xf_lista xfce4-panel "$p/foreground-2" 1 0.271 0.353 1 &&
      xf_lista xfce4-panel "$p/bars-color" 1 0.271 0.353 1 && g=$((g + 1))
  done
  [ $g -gt 0 ] && ok "gráfico da CPU em vermelho"
  # Whisker Menu antigo: configuração em arquivo
  for f in "$CFG"/xfce4/panel/whiskermenu-*.rc; do
    [ -f "$f" ] && grep -q '^button-icon=' "$f" || continue
    [ -e "$f.antes-itachi" ] || cp -p "$f" "$f.antes-itachi"
    sed -i "s|^button-icon=.*|button-icon=$TEMA_DIR/sharingan.svg|" "$f" && m=$((m + 1))
    info "$(basename "$f"): o painel pega na próxima entrada (ou: xfce4-panel -r)"
  done
  if [ $m -gt 0 ]; then ok "botão do menu com o Sharingan"; else aviso "não achei o botão do menu (Whisker Menu) no painel"; fi
  # o painel relê tudo (o gráfico da CPU só muda assim)
  if command -v xfce4-panel >/dev/null; then
    xfce4-panel -r >/dev/null 2>&1 && info "painel reiniciado para pegar as cores"
  fi
}

# AccountsService: de onde o LightDM e o menu do Kali tiram a foto do usuário (pelo D-Bus do sistema)
contas() { gdbus call --system --dest org.freedesktop.Accounts "$@" 2>/dev/null; }
conta_obj() {    # caminho do seu usuário no AccountsService (/org/freedesktop/Accounts/User1000)
  local r
  r=$(contas --object-path /org/freedesktop/Accounts --method org.freedesktop.Accounts.FindUserByName "$(id -un)") || return 1
  r=${r#*\'}; r=${r%%\'*}
  [[ $r == /* ]] && echo "$r"
}
conta_foto() {   # caminho: troca a foto da conta ("" volta para a padrão)
  $SUDO gdbus call --system --dest org.freedesktop.Accounts --object-path "$1" \
    --method org.freedesktop.Accounts.User.SetIconFile "$2" >/dev/null 2>&1
}

passo_foto() {
  passo "Passo 9 — Sua foto de usuário: o Sharingan"
  local obj icone
  if [ ! -e "$ESTADO/face-antes" ] && [ ! -L "$ESTADO/face-antes" ] && [ ! -e "$ESTADO/face-nao-havia" ]; then
    if [ -e "$HOME/.face" ] || [ -L "$HOME/.face" ]; then cp -P "$HOME/.face" "$ESTADO/face-antes"
    else : > "$ESTADO/face-nao-havia"; fi
  fi
  rm -f "$HOME/.face" && install -m 0644 "$AQUI/foto-itachi.png" "$HOME/.face" && ok "~/.face: o Sharingan"
  if command -v gdbus >/dev/null && obj=$(conta_obj); then
    precisa_sudo || return 1
    if [ ! -e "$ESTADO/icone-antes" ] && [ ! -e "$ESTADO/icone-nao-havia" ]; then   # guarda a foto de antes
      icone=$(contas --object-path "$obj" --method org.freedesktop.DBus.Properties.Get org.freedesktop.Accounts.User IconFile)
      icone=${icone#*\'}; icone=${icone%%\'*}
      if [ -n "$icone" ] && $SUDO test -s "$icone"; then $SUDO cat "$icone" > "$ESTADO/icone-antes"
      else : > "$ESTADO/icone-nao-havia"; fi
    fi
    if conta_foto "$obj" "$HOME/.face"; then
      ok "foto da conta: o Sharingan no topo do menu e na tela de login"
    else
      aviso "o AccountsService não aceitou a foto; o ~/.face já vale para o menu"
    fi
  else
    info "sem o AccountsService: só o ~/.face (o menu do Kali usa ele)"
  fi
  info "se o menu não mudar na hora, saia e entre de novo no Kali"
}
foto_volta() {   # o desfazer da foto
  local obj foto=""
  if [ -e "$ESTADO/face-antes" ] || [ -L "$ESTADO/face-antes" ]; then
    rm -f "$HOME/.face" && cp -P "$ESTADO/face-antes" "$HOME/.face" && rm -f "$ESTADO/face-antes" && ok "~/.face de antes de volta"
  elif [ -e "$ESTADO/face-nao-havia" ]; then
    rm -f "$HOME/.face" "$ESTADO/face-nao-havia"
  fi
  if [ -e "$ESTADO/icone-antes" ] || [ -e "$ESTADO/icone-nao-havia" ]; then
    [ -s "$ESTADO/icone-antes" ] && foto=$ESTADO/icone-antes
    if command -v gdbus >/dev/null && obj=$(conta_obj) && precisa_sudo && conta_foto "$obj" "$foto"; then
      rm -f "$ESTADO/icone-antes" "$ESTADO/icone-nao-havia"
      ok "foto da conta de antes de volta"
    else
      aviso "a foto da conta ficou como está (rode o desfazer de novo na sessão do Kali)"
    fi
  fi
}

passo_login() {
  passo "Passo 10 — Tela de login"
  precisa_sudo || return 1
  local L=$R/etc/lightdm/lightdm-gtk-greeter.conf X=$R/etc/xrdp/xrdp.ini papel=$PAPEL_DIR/papel-itachi.png
  [ -f "$R$papel" ] || papel=$PAPEL_DIR/papel-itachi.svg
  [ -f "$R$papel" ] || { aviso "rode antes o passo papel (a tela de login usa a mesma imagem)"; return 1; }
  local t
  if [ -f "$L" ]; then
    como_root conf_define "$L" greeter background "$papel"
    como_root conf_define "$L" greeter user-background false
    for t in Kali-Red-Dark "$NOME"; do
      [ -d "$R/usr/share/themes/$t" ] && { como_root conf_define "$L" greeter theme-name "$t"; break; }
    done
    for t in Flat-Remix-Red-Dark "$NOME"; do
      [ -d "$R/usr/share/icons/$t" ] && { como_root conf_define "$L" greeter icon-theme-name "$t"; break; }
    done
    [ -f "$R$TEMA_DIR/sharingan.svg" ] && como_root conf_define "$L" greeter default-user-image "$TEMA_DIR/sharingan.svg"
    ok "LightDM (login fora da sessão aprimorada): papel, tema escuro vermelho e o Sharingan no lugar da foto"
  else
    info "sem o LightDM ($L): pulei"
  fi
  if [ -f "$X" ]; then
    como_root conf_define "$X" Globals ls_top_window_bg_color 0c0a0d
    como_root conf_define "$X" Globals blue 8b0a1a
    como_root conf_define "$X" Globals ls_title 'KALI // ITACHI'
    ok "xrdp (janela do Hyper-V): fundo preto e barra carmim, a partir da próxima vez que o Kali ligar"
  else
    info "sem o xrdp: pulei"
  fi
}

passo_estado() {
  passo "Estado do tema"
  if tem_xfce; then
    info "aparência: $(xf_le xsettings /Net/ThemeName) | ícones: $(xf_le xsettings /Net/IconThemeName) | bordas: $(xf_le xfwm4 /general/theme)"
    info "papel: $(xfconf-query -c xfce4-desktop -l -v 2>/dev/null | awk '/last-image/ { print $2 }' | sort -u | tr '\n' ' ')"
  else
    info "fora da sessão do XFCE: sem os valores dela"
  fi
  info "terminal: $(sed -n 's/^colorScheme=//p' "$QINI" 2>/dev/null) | modo: $([ -e "$HOME/.itachi-tsukuyomi" ] && echo Tsukuyomi || echo Itachi) | genjutsu: $([ -e "$HOME/.itachi-genjutsu-desligado" ] && echo desligado || echo ligado) | foto: $(cmp -s "$HOME/.face" "$AQUI/foto-itachi.png" && echo Sharingan || echo outra)"
  info "comando tema: $(grep -qx matrix "$HOME/.kali-tema" 2>/dev/null && echo 'matrix (Máscara verde)' || echo Itachi)$([ -e "$ESTADO/xfconf-itachi.tsv" ] && echo ' | janelas, ícones e painel: os de antes do Itachi')"
  info "~/.zshrc: $(grep -c '^# >>> itachi' "$HOME/.zshrc" 2>/dev/null) bloco(s) do Itachi, $(grep -c '^#itachi# ' "$HOME/.zshrc" 2>/dev/null) linha(s) da Máscara pausada(s)"
  info "guardado para o desfazer: $(wc -l < "$XF_ANTES") valor(es) do XFCE e $(wc -l < "$QT_ANTES") do QTerminal ($ESTADO)"
}

passo_desfazer() {
  passo "Desfazer: tudo como estava antes do tema Itachi"
  local xfce_ok=0 canal prop modo val antes sudo_ok=0 f; local -a nums
  precisa_sudo && sudo_ok=1
  if tem_xfce; then
    while IFS=$'\t' read -r canal prop modo val; do
      [ -n "$canal" ] || continue
      case $modo in
        S) LC_ALL=C.UTF-8 xfconf-query -c "$canal" -p "$prop" -s "$val" 2>/dev/null ;;
        A) read -r -a nums <<< "$val"; xf_numeros "$canal" "$prop" "${nums[@]}" 2>/dev/null ;;
        *) xfconf-query -c "$canal" -p "$prop" -r 2>/dev/null ;;
      esac
    done < "$XF_ANTES"
    command -v xfce4-panel >/dev/null && xfce4-panel -r >/dev/null 2>&1
    ok "XFCE: papel, aparência, ícones, bordas e painel como antes ($(wc -l < "$XF_ANTES") valores)"
    : > "$XF_ANTES"
    rm -f "$ESTADO/xfconf-itachi.tsv"          # os do Itachi guardados pelo "tema matrix"
    xfce_ok=1
  else
    aviso "fora da sessão do XFCE: os valores do XFCE ficam para depois (rode o desfazer de novo pelo menu do Kali)"
  fi
  if awk -F'\t' '$1 == "usuario" { a = 1 } END { exit !a }' "$QT_ANTES"; then
    antes=$(awk -F'\t' '$1 == "usuario" { print $2 }' "$QT_ANTES")
    if [ -n "$antes" ]; then ini_define "$QINI" colorScheme "$antes"; else sed -i '/^colorScheme=/d' "$QINI"; fi
    ok "seu terminal: ${antes:-padrão do Kali}"
  fi
  zshrc_tira "$HOME/.zshrc" && ok "~/.zshrc sem o Itachi$(grep -q 'mascara verde' "$HOME/.zshrc" && echo ' (a Máscara verde voltou)')"
  for f in "$CFG"/xfce4/panel/whiskermenu-*.rc; do [ -f "$f.antes-itachi" ] && restaura "$f"; done
  rm -f "$HOME/.itachi-sem-arte" "$HOME/.itachi-tsukuyomi" "$HOME/.itachi-genjutsu-desligado" "$HOME/.kali-tema"
  foto_volta
  if [ $sudo_ok = 1 ]; then
    if awk -F'\t' '$1 == "root" { a = 1 } END { exit !a }' "$QT_ANTES"; then
      antes=$(awk -F'\t' '$1 == "root" { print $2 }' "$QT_ANTES")
      if [ -n "$antes" ]; then como_root ini_define "$RQINI" colorScheme "$antes"
      else como_root sed -i '/^colorScheme=/d' "$RQINI"; fi
      ok "terminal do root: ${antes:-padrão do Kali}"
    fi
    : > "$QT_ANTES"
    como_root zshrc_tira "$R/root/.zshrc" && ok "/root/.zshrc sem o Itachi"
    $SUDO rm -f "$R/root/.itachi-tsukuyomi" "$R/root/.itachi-genjutsu-desligado" "$R/root/.kali-tema"
    como_root restaura "$R/etc/lightdm/lightdm-gtk-greeter.conf"
    como_root restaura "$R/etc/xrdp/xrdp.ini"
    ok "tela de login (LightDM e xrdp) como antes"
    if [ $xfce_ok = 1 ]; then
      $SUDO rm -rf "$R/usr/share/themes/$NOME" "$R/usr/share/icons/$NOME" "$R$PAPEL_DIR" "$R$TEMA_DIR"
      $SUDO rm -f "$R"/usr/share/qtermwidget*/color-schemes/Itachi.colorscheme \
                  "$R"/usr/share/qtermwidget*/color-schemes/ItachiRoot.colorscheme \
                  "$R"/usr/share/qtermwidget*/color-schemes/Tsukuyomi.colorscheme "$R/usr/local/bin/corvos" \
                  "$R/usr/local/bin/genjutsu"
      ok "arquivos do tema apagados (tema, ícones, papéis de parede, itachi.zsh e esquemas do terminal)"
    fi
  else
    aviso "sem sudo: o root, a tela de login e os arquivos do sistema ficaram como estão"
  fi
  info "abra um terminal novo; as cópias ~/.zshrc.antes-itachi e /root/.zshrc.antes-itachi ficam, por garantia"
}

falhas=0
roda() { "$@" || falhas=$((falhas + 1)); }
case ${1:-} in
  terminal) roda passo_terminal ;;
  prompt)   roda passo_prompt ;;
  papel)    roda passo_papel "${2:-itachi}" ;;
  tema)     roda passo_tema ;;
  icones|ícones) roda passo_icones ;;
  painel)   roda passo_painel ;;
  foto)     roda passo_foto ;;
  login)    roda passo_login ;;
  tudo)
    roda passo_terminal; roda passo_prompt; roda passo_papel "${2:-itachi}"; roda passo_tema
    roda passo_icones; roda passo_painel; roda passo_foto; roda passo_login
    passo "Pronto"
    info "abra um terminal novo para ver o prompt e o olho; o resto já mudou"
    info "para voltar tudo: bash $0 desfazer" ;;
  estado)   roda passo_estado ;;
  desfazer) roda passo_desfazer ;;
  *) sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
[ $falhas -eq 0 ] || { echo; aviso "$falhas passo(s) com problema: veja as mensagens acima"; exit 1; }
