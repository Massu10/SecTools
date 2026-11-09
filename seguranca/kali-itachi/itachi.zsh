# Tema Itachi: prompt, cores da digitação, da sugestão automática e do man, e o Sharingan ao abrir o terminal.
# Só visual. Instalado pelo instalar-itachi.sh em /usr/local/share/itachi/ (dono root, 0644): o .zshrc do usuário e o
# do root só têm uma linha que lê o tema.zsh, e ele carrega este arquivo (ou a Máscara verde, depois do "tema matrix").
# Comandos: itachi (mostra o olho) | itachi desligar (não mostrar ao abrir o terminal) | itachi ligar
#           tsukuyomi  liga/desliga o modo invertido: terminal vermelho, prompt preto e branco, olho e papel de parede
#                      do Tsukuyomi (a escolha fica salva em ~/.itachi-tsukuyomi)
#           corvos     descanso de tela (programa à parte, em /usr/local/bin)
#           genjutsu   liga/desliga o genjutsu nos resultados: o que cada comando escreve chega como um bando de corvos
#                      (ligado por padrão; a escolha fica salva) | genjutsu <comando>: só este comando com os corvos
#                      Alt+Enter: roda a linha digitada ao contrário (sem os corvos quando ligado, com eles quando não)
#           tema matrix  troca para a Máscara verde (o comando fica no tema.zsh)
[[ -o interactive ]] || return 0

typeset -g _ITACHI_DIR=/usr/local/share/itachi _ITACHI_PAPEIS=/usr/share/backgrounds/itachi
# paletas (24 bits). moldura: ┌──└─ | carmim: ㉿ e separadores | brasa: ◉, ❯ e erros | osso: nomes e comandos
# cinza: máquina e opções | sombra: comentários e sugestão | sangue: linhas do painel | man/realce: páginas do man
typeset -gA _IT_ITACHI=(
  sangue '#5c0a14' moldura '#8a1526' carmim '#c8102e' brasa '#ff455a' osso '#ece3e5' cinza '#8d7f85'
  sombra '#5e5357' roxo '#9e68c4' ambar '#d4a24c' caminho '#c4babe' man '#c8102e' realce_fg '#ece3e5' realce_bg '#5c0a14'
)
typeset -gA _IT_TSUKUYOMI=(
  sangue '#14040a' moldura '#14040a' carmim '#14040a' brasa '#ffffff' osso '#fff4f5' cinza '#f2c4ca'
  sombra '#d6808e' roxo '#f3c8ff' ambar '#ffe08a' caminho '#ffe6e9' man '#ffffff' realce_fg '#14040a' realce_bg '#ffe6e9'
)
typeset -gA _IT
_itachi_tsukuyomi() { [[ -e ~/.itachi-tsukuyomi ]] }
_itachi_paleta() {
  if _itachi_tsukuyomi; then _IT=("${(@kv)_IT_TSUKUYOMI}"); else _IT=("${(@kv)_IT_ITACHI}"); fi
}
_itachi_cor() {   # _itachi_cor <estilo> <#rrggbb>: o código de cor de 24 bits em REPLY (sem abrir subprocesso)
  local h=${2#\#}
  REPLY=$'\e['"${1:+$1;}38;2;$(( 16#${h[1,2]} ));$(( 16#${h[3,4]} ));$(( 16#${h[5,6]} ))m"
}

# prompt: ┌──(◉ usuário㉿máquina)─[pasta] / └─❯   (root: moldura vermelha e #). Ctrl+P alterna uma e duas linhas.
setopt prompt_subst
_itachi_prompt() {
  local m="%F{${_IT[moldura]}}" o="%F{${_IT[brasa]}}" n="%F{${_IT[osso]}}" h="%F{${_IT[cinza]}}" c="%F{${_IT[carmim]}}"
  local sinal='❯' venv='${VIRTUAL_ENV:+(${VIRTUAL_ENV:t})─}'
  if (( EUID == 0 )); then m=$c n=$o sinal='#'; fi
  case ${PROMPT_ALTERNATIVE:-twoline} in
    oneline)
      PROMPT="${o}◉ %B${n}%n%b${c}㉿${h}%m${m}:%B${n}%~%b ${o}%B${sinal}%b%f " ;;
    *)
      PROMPT="${m}┌──${venv}(${o}◉ %B${n}%n%b${c}㉿${h}%m${m})─[%B${n}%(6~.%-1~/…/%4~.%5~)%b${m}]"$'\n'"${m}└─${o}%B${sinal}%b%f " ;;
  esac
  RPROMPT="%(?.. %F{${_IT[brasa]}}%? %B✘%b%f)%(1j. %F{${_IT[ambar]}}%j %B⚙%b%f.)"
}
configure_prompt() { _itachi_prompt }      # o toggle_oneline_prompt do Kali (Ctrl+P) chama este

# cores do que se digita (zsh-syntax-highlighting do Kali), da sugestão automática e das páginas do man
_itachi_cores() {
  if (( ${+ZSH_HIGHLIGHT_STYLES} )); then
    ZSH_HIGHLIGHT_STYLES[unknown-token]="fg=${_IT[brasa]},bold,underline"
    ZSH_HIGHLIGHT_STYLES[reserved-word]="fg=${_IT[roxo]},bold"
    ZSH_HIGHLIGHT_STYLES[alias]="fg=${_IT[osso]},bold"
    ZSH_HIGHLIGHT_STYLES[suffix-alias]="fg=${_IT[osso]},underline"
    ZSH_HIGHLIGHT_STYLES[global-alias]="fg=${_IT[osso]},bold"
    ZSH_HIGHLIGHT_STYLES[builtin]="fg=${_IT[osso]},bold"
    ZSH_HIGHLIGHT_STYLES[function]="fg=${_IT[osso]},bold"
    ZSH_HIGHLIGHT_STYLES[command]="fg=${_IT[osso]},bold"
    ZSH_HIGHLIGHT_STYLES[precommand]="fg=${_IT[brasa]},italic"
    ZSH_HIGHLIGHT_STYLES[commandseparator]="fg=${_IT[carmim]},bold"
    ZSH_HIGHLIGHT_STYLES[hashed-command]="fg=${_IT[osso]},bold"
    ZSH_HIGHLIGHT_STYLES[autodirectory]="fg=${_IT[osso]},underline"
    ZSH_HIGHLIGHT_STYLES[path]="fg=${_IT[caminho]},underline"
    ZSH_HIGHLIGHT_STYLES[globbing]="fg=${_IT[roxo]},bold"
    ZSH_HIGHLIGHT_STYLES[history-expansion]="fg=${_IT[roxo]},bold"
    ZSH_HIGHLIGHT_STYLES[single-hyphen-option]="fg=${_IT[cinza]}"
    ZSH_HIGHLIGHT_STYLES[double-hyphen-option]="fg=${_IT[cinza]}"
    ZSH_HIGHLIGHT_STYLES[back-quoted-argument]="fg=${_IT[roxo]}"
    ZSH_HIGHLIGHT_STYLES[single-quoted-argument]="fg=${_IT[ambar]}"
    ZSH_HIGHLIGHT_STYLES[double-quoted-argument]="fg=${_IT[ambar]}"
    ZSH_HIGHLIGHT_STYLES[dollar-quoted-argument]="fg=${_IT[ambar]}"
    ZSH_HIGHLIGHT_STYLES[dollar-double-quoted-argument]="fg=${_IT[brasa]}"
    ZSH_HIGHLIGHT_STYLES[assign]="fg=${_IT[osso]}"
    ZSH_HIGHLIGHT_STYLES[redirection]="fg=${_IT[carmim]},bold"
    ZSH_HIGHLIGHT_STYLES[comment]="fg=${_IT[sombra]},italic"
    ZSH_HIGHLIGHT_STYLES[arg0]="fg=${_IT[osso]},bold"
  fi
  typeset -g ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE="fg=${_IT[sombra]}"
  local REPLY h=${_IT[realce_bg]#\#}
  export GROFF_NO_SGR=1
  _itachi_cor 1 ${_IT[brasa]}; export LESS_TERMCAP_mb=$REPLY
  _itachi_cor 1 ${_IT[man]}; export LESS_TERMCAP_md=$REPLY
  _itachi_cor 1 ${_IT[realce_fg]}; export LESS_TERMCAP_so="${REPLY}"$'\e['"48;2;$(( 16#${h[1,2]} ));$(( 16#${h[3,4]} ));$(( 16#${h[5,6]} ))m"
  _itachi_cor 4 ${_IT[osso]}; export LESS_TERMCAP_us=$REPLY
  export LESS_TERMCAP_me=$'\e[0m' LESS_TERMCAP_se=$'\e[0m' LESS_TERMCAP_ue=$'\e[0m'
}

# o olho (itachi.ans; no modo tsukuyomi, tsukuyomi.ans) com o painel do sistema ao lado
_itachi_arte() {
  emulate -L zsh
  local Z=$'\e[0m' arq=$_ITACHI_DIR/itachi.ans
  _itachi_tsukuyomi && [[ -r $_ITACHI_DIR/tsukuyomi.ans ]] && arq=$_ITACHI_DIR/tsukuyomi.ans
  local REPLY T C M L V S
  _itachi_cor 1 ${_IT[brasa]}; T=$REPLY
  _itachi_cor '' ${_IT[carmim]}; C=$REPLY
  _itachi_cor '' ${_IT[sangue]}; M=$REPLY
  _itachi_cor '' ${_IT[cinza]}; L=$REPLY
  _itachi_cor '' ${_IT[osso]}; V=$REPLY
  _itachi_cor 3 ${_IT[sombra]}; S=$REPLY
  local -a arte info redes
  [[ -r $arq ]] && arte=("${(@f)$(<$arq)}")

  local seg=$(</proc/uptime) ligado
  seg=${seg%%.*}
  if (( seg >= 3600 )); then ligado="$(( seg / 3600 )) h $(( seg % 3600 / 60 )) min"; else ligado="$(( seg / 60 )) min"; fi
  local sistema=$(. /etc/os-release 2>/dev/null; print -r -- "${PRETTY_NAME:-Linux}")
  local memoria=$(awk '/^MemTotal:/{t=$2} /^MemAvailable:/{a=$2} END{if(t) printf "%.1f / %.1f GiB", (t-a)/1048576, t/1048576}' /proc/meminfo 2>/dev/null)
  local disco=$(df -h / 2>/dev/null | awk 'NR==2{print $3" / "$2" ("$5")"}')
  local nome estado end resto
  ip -4 -br addr 2>/dev/null | while read -r nome estado end resto; do
    [[ $nome == lo ]] && continue
    redes+=("${nome%%@*}|${end%%/*}")
  done
  # nome em japonês só se houver fonte para ele (sudo apt install fonts-noto-cjk); senão, em letras latinas
  local -a cjk=(/usr/share/fonts/**/(*CJK*|*[Tt]akao*|ipa*.ttf|IPA*.ttf)(N[1]))

  local linha="${M}────────────────────────────────────────${Z}"
  if (( EUID == 0 )); then
    info+=("${T}☁  R O O T  ☁${Z}  ${L}cada comando tem um preço${Z}")
  elif _itachi_tsukuyomi; then
    if (( ${#cjk} )); then info+=("${T}月読${Z}   ${L}T S U K U Y O M I${Z}"); else info+=("${T}T S U K U Y O M I${Z}"); fi
  elif (( ${#cjk} )); then
    info+=("${T}うちは イタチ${Z}   ${L}U C H I H A  ·  I T A C H I${Z}")
  else
    info+=("${T}U C H I H A   ·   I T A C H I${Z}")
  fi
  info+=("$linha")
  info+=("${L}usuário  ${V}${USER:-$(id -un)}${L} @ ${V}${HOST}${Z}")
  info+=("${L}sistema  ${V}${sistema}${Z}")
  info+=("${L}núcleo   ${V}$(uname -r)${Z}")
  info+=("${L}ligado   ${V}${ligado}${Z}")
  [[ -n $memoria ]] && info+=("${L}memória  ${V}${memoria}${Z}")
  [[ -n $disco ]] && info+=("${L}disco    ${V}${disco}${Z}")
  local r
  for r in $redes; do info+=("${L}${(r:9:)${r%%|*}}${T}${r#*|}${Z}"); done
  (( ${#redes} )) || info+=("${L}rede     ${T}sem IP${Z}")
  info+=("$linha")
  info+=("${S}toda ilusão começa com um olhar${Z}")
  info+=("${C}◉ ${V}enxergue além ${L}·${V} hackeie com ética${Z}")
  local cmds="${V}tsukuyomi${L}"
  (( ${+commands[corvos]} )) && cmds+=" · ${V}corvos${L}"
  info+=("${L}comandos ${cmds} · ${V}itachi desligar${Z}")
  if (( ${+commands[genjutsu]} )); then
    if _genjutsu_ligado; then
      info+=("${L}genjutsu ${T}ligado${L} · ${V}genjutsu${L} desliga · ${V}Alt+Enter${L} sem${Z}")
    else
      info+=("${L}genjutsu ${V}desligado${L} · ${V}genjutsu${L} liga${Z}")
    fi
  fi
  if (( ${+functions[tema]} )) && [[ -r /usr/local/share/mascara/mascara.zsh ]]; then
    info+=("${L}tema     ${T}itachi${L} · ${V}tema matrix${L} troca para a Máscara${Z}")
  fi

  local larg=${COLUMNS:-80} i x off n vazio
  printf -v vazio '%40s' ''
  print
  if (( ${#arte} && larg >= 92 )); then
    off=$(( (${#arte} - ${#info}) / 2 )); (( off < 0 )) && off=0
    n=$(( ${#arte} > ${#info} + off ? ${#arte} : ${#info} + off ))
    for (( i = 1; i <= n; i++ )); do
      x=''; (( i > off )) && x=${info[i-off]}
      print -r -- "  ${arte[i]:-$vazio}   $x"
    done
  else
    if (( ${#arte} && larg >= 44 )); then for x in "${arte[@]}"; do print -r -- "  $x"; done; print; fi
    for x in "${info[@]}"; do print -r -- "  $x"; done
  fi
  print
}

itachi() {
  case $1 in
    desligar) : >| ~/.itachi-sem-arte && print 'o olho não aparece mais ao abrir o terminal (volta com: itachi ligar)' ;;
    ligar)    rm -f ~/.itachi-sem-arte && print 'o olho volta a aparecer ao abrir o terminal' ;;
    *)        _itachi_arte ;;
  esac
}

# ---------------------------------------------------------------- modo tsukuyomi
# esquema de cores do QTerminal (vale para as abas e janelas novas; o QTerminal relê o arquivo sozinho)
_itachi_qterminal() {
  emulate -L zsh
  local ini=${XDG_CONFIG_HOME:-$HOME/.config}/qterminal.org/qterminal.ini
  [[ $1 =~ '^[A-Za-z0-9_. -]+$' && -f $ini && -w $ini ]] || return 1
  if grep -q '^colorScheme=' $ini; then
    sed -i "s/^colorScheme=.*/colorScheme=$1/" $ini
  else
    grep -q '^\[General\]' $ini || return 1
    sed -i "/^\[General\]/a colorScheme=$1" $ini
  fi
}
# papel de parede do XFCE em todas as telas e áreas de trabalho (só o do usuário; o root não tem área de trabalho)
_itachi_papel() {
  emulate -L zsh
  (( EUID && ${+commands[xfconf-query]} )) && [[ -n $DISPLAY ]] || return 1
  local arq=$_ITACHI_PAPEIS/$1.png p feito=1
  [[ -r $arq ]] || arq=$_ITACHI_PAPEIS/$1.svg
  [[ -r $arq ]] || return 1
  for p in ${(f)"$(xfconf-query -c xfce4-desktop -l 2>/dev/null)"}; do
    [[ $p == */last-image ]] || continue
    xfconf-query -c xfce4-desktop -p $p -s $arq 2>/dev/null && feito=0
  done
  return $feito
}
# O QTerminal não troca as cores de uma aba aberta: abre uma aba nova na mesma pasta (pelo D-Bus dele), já com o
# esquema novo, e fecha esta. Só quando nada roda nesta aba e o shell é o da própria aba.
_itachi_reabrir_aba() {
  emulate -L zsh
  (( ${#jobstates} == 0 && ${+commands[gdbus]} )) || return 1
  [[ $(ps -o comm= -p $PPID 2>/dev/null) == qterminal ]] || return 1
  local servico=org.lxqt.QTerminal-$PPID resposta janela dir=${${PWD//\\/\\\\}//\'/\\\'}
  resposta=$(gdbus call --session --timeout 3 --dest $servico --object-path / \
             --method org.lxqt.QTerminal.Process.getActiveWindow 2>/dev/null) || return 1
  janela=${${resposta#*\'}%%\'*}
  [[ $janela == /* ]] || return 1
  resposta=$(gdbus call --session --timeout 3 --dest $servico --object-path $janela \
             --method org.lxqt.QTerminal.Window.newTab "{'workingDirectory': <'$dir'>}" 2>/dev/null) || return 1
  [[ $resposta == *objectpath* ]] || return 1
  exit
}
tsukuyomi() {
  emulate -L zsh
  local esquema papel
  if _itachi_tsukuyomi; then
    rm -f ~/.itachi-tsukuyomi
    esquema=Itachi papel=papel-itachi
    (( EUID == 0 )) && esquema=ItachiRoot
  else
    : >| ~/.itachi-tsukuyomi
    esquema=Tsukuyomi papel=papel-tsukuyomi
  fi
  _itachi_qterminal $esquema || print -r -- "  (não achei o qterminal.ini: as cores do terminal ficam como estão)"
  _itachi_papel $papel
  _itachi_paleta; configure_prompt; _itachi_cores
  _itachi_reabrir_aba
  # não deu para reabrir a aba (nada roda nela? é o QTerminal?): o prompt já mudou; as cores vêm na aba nova
  if _itachi_tsukuyomi; then print -r -- "◉ Tsukuyomi ligado"; else print -r -- "◉ de volta ao Itachi"; fi
  print -r -- "  abra uma aba nova (Ctrl+Shift+T) para ver as cores do terminal"
}

# ---------------------------------------------------------------- genjutsu nos resultados
# Ligado (padrão; "genjutsu" desliga e liga, fica salvo em ~/.itachi-genjutsu-desligado): antes de cada comando o zsh
# liga a saída dele a um terminal falso criado pelo "genjutsu --capturar" (o comando continua vendo um terminal: mesmas
# cores e colunas) e, quando ele acaba, o resultado chega com os corvos. Programas de tela cheia, shells e comandos que
# mexem no próprio shell rodam normais (lista abaixo); qualquer linha: Alt+Enter roda ao contrário. É o mesmo mecanismo
# da chuva da Máscara verde (kali-visual/mascara.zsh). Dentro destas funções o programa é chamado com "command
# genjutsu", porque o comando que liga e desliga tem o mesmo nome.
zmodload zsh/zselect 2>/dev/null                    # pausas de centésimos de segundo sem chamar o sleep
typeset -ga _GENJUTSU_FORA=(
  vi vim nvim vimdiff view nano pico emacs less more most man info pinfo top htop btop atop iotop iftop nethogs watch
  tmux screen ssh telnet ftp sftp ncftp nc ncat netcat socat rlwrap msfconsole msfdb mysql mariadb psql sqlite3
  redis-cli mongosh gdb r2 radare2 su login passwd chsh chfn exec exit logout clear reset tput stty cd pushd popd
  source . fg bg jobs wait disown read vared fc apt apt-get aptitude dpkg docker podman git
  crontab visudo vipw sudoedit nmtui alsamixer mc ranger nnn lynx w3m elinks links tig wifite airodump-ng airmon-ng
  kismet bettercap mitmproxy ettercap minicom setsid nohup
  genjutsu corvos tsukuyomi tema matrix chuva cores mascara
)
typeset -ga _GENJUTSU_FORA_SEM_ARGS=(python python2 python3 ipython ipython3 irb node php lua perl ruby bash zsh sh dash fish bc)
typeset -ga _GENJUTSU_PAGINADORES=(PAGER SYSTEMD_PAGER GIT_PAGER MANPAGER)
typeset -gA _GENJUTSU_PAG_ANTES
_genjutsu_ligado() { [[ ! -e ~/.itachi-genjutsu-desligado ]] }

# a linha tem de rodar sem os corvos? (tela cheia, shell interativo, segundo plano, comando que mexe no próprio shell)
_genjutsu_fora() {
  emulate -L zsh
  setopt extended_glob
  local -a w=(${(z)1}) apelido
  local i=1 n=${#w} t cmd nargs segue
  for t in $w; do [[ $t == ('&'|'&!'|'&|') ]] && return 0; done
  while (( i <= n )); do
    while (( i <= n )); do                              # atribuições e prefixos (sudo, env, time...)
      t=${w[i]}
      if [[ $t == [[:alpha:]_][[:alnum:]_]#=* ]]; then (( i++ )); continue; fi
      case $t in
        (sudo|doas)
          (( i++ ))
          while (( i <= n )) && [[ ${w[i]} == -* ]]; do
            [[ ${w[i]} == (-u|-g|-C|-D|-h|-p|-r|-t|-U|-T|--user|--group|--chdir|--prompt|--role|--type|--host|--other-user|--close-from|--command-timeout) ]] && (( i++ ))
            (( i++ ))
          done ;;
        (env|nice|ionice|time|command|builtin|noglob|nocorrect|proxychains|proxychains4|torsocks|stdbuf|timeout|unbuffer)
          (( i++ ))
          while (( i <= n )) && [[ ${w[i]} == (-*|[[:alpha:]_][[:alnum:]_]#=*) ]]; do (( i++ )); done
          [[ $t == timeout && ${w[i]} == [0-9]* ]] && (( i++ )) ;;
        (*) break ;;
      esac
    done
    (( i > n )) && return 0                             # sudo -i, sudo -s... abrem um shell
    cmd=${w[i]}
    if (( ${+aliases[$cmd]} )); then                    # ${${(z)x}[1]} daria a 1ª letra se o apelido tiver 1 palavra
      apelido=(${(z)aliases[$cmd]})
      cmd=${apelido[1]}
    fi
    cmd=${cmd:t}
    (( ${_GENJUTSU_FORA[(Ie)$cmd]} )) && return 0
    nargs=0 segue=0
    for (( i++; i <= n; i++ )); do
      t=${w[i]}
      if [[ $t == ('|'|'||'|'&&'|';'|'|&') ]]; then (( i++ )); break; fi
      [[ $t == -* ]] || (( nargs++ ))
      [[ $t == (-f|-F|--follow*|-w) ]] && segue=1
    done
    (( nargs == 0 && ${_GENJUTSU_FORA_SEM_ARGS[(Ie)$cmd]} )) && return 0
    [[ $cmd == (tail|journalctl|dmesg) ]] && (( segue )) && return 0
  done
  return 1
}

# os paginadores viram cat enquanto a saída vai para o terminal falso (um less ali ficaria invisível)
_genjutsu_paginadores() {
  local v
  if [[ -n $1 ]]; then
    _GENJUTSU_PAG_ANTES=()
    for v in $_GENJUTSU_PAGINADORES; do
      [[ -v $v ]] && _GENJUTSU_PAG_ANTES[$v]=${(P)v}
      export $v=$1
    done
  else
    for v in $_GENJUTSU_PAGINADORES; do
      if (( ${+_GENJUTSU_PAG_ANTES[$v]} )); then export $v=${_GENJUTSU_PAG_ANTES[$v]}; else unset $v; fi
    done
  fi
}

# começa o "genjutsu --capturar": o terminal falso fica em $_GENJUTSU_PTS e os arquivos em $_GENJUTSU_BASE.*
_genjutsu_abrir() {
  emulate -L zsh
  local dir=${XDG_RUNTIME_DIR:-} i
  if [[ -z $dir || ! -d $dir || ! -w $dir || ! -O $dir ]]; then
    [[ -n $_GENJUTSU_TMP && -d $_GENJUTSU_TMP ]] ||
      typeset -g _GENJUTSU_TMP=$(mktemp -d "${TMPDIR:-/tmp}/genjutsu.XXXXXX" 2>/dev/null)
    dir=$_GENJUTSU_TMP
  fi
  [[ -n $dir && -d $dir ]] || return 1
  typeset -g _GENJUTSU_BASE=$dir/genjutsu.$$ _GENJUTSU_PTS=
  rm -f -- $_GENJUTSU_BASE.{pty,fim,saida}{,.tmp}
  command genjutsu --capturar $_GENJUTSU_BASE </dev/null 2>/dev/null &!
  for (( i = 0; i < 100; i++ )); do
    [[ -s $_GENJUTSU_BASE.pty ]] && break
    _genjutsu_pausa
  done
  [[ -s $_GENJUTSU_BASE.pty ]] && _GENJUTSU_PTS=$(<$_GENJUTSU_BASE.pty)
  if [[ $_GENJUTSU_PTS != /dev/pts/<-> || ! -w $_GENJUTSU_PTS ]]; then
    : >| $_GENJUTSU_BASE.fim 2>/dev/null                # se o ajudante ainda subir, ele sai sozinho
    unset _GENJUTSU_BASE _GENJUTSU_PTS
    return 1
  fi
}

# preexec: a saída do comando vai para o terminal falso
_genjutsu_antes() {
  local inverte=$_GENJUTSU_INVERTE
  _GENJUTSU_INVERTE=
  (( ${+commands[genjutsu]} )) || return 0
  (( ${+_GENJUTSU_BASE} )) || [[ ! -t 1 ]] && return 0
  local -a w=(${(z)1})
  if [[ ${w[1]} == genjutsu && -n ${w[2]} && ${w[2]} != (ligar|desligar|on|off) ]]; then
    _genjutsu_fora "${(j: :)w[2,-1]}" && return 0       # genjutsu <comando>: com os corvos mesmo desligado
  else
    if [[ -n $inverte ]]; then _genjutsu_ligado && return 0; else _genjutsu_ligado || return 0; fi
    _genjutsu_fora "$1" && return 0
  fi
  _genjutsu_abrir || return 0
  typeset -g _GENJUTSU_SAIDA _GENJUTSU_ERRO
  exec {_GENJUTSU_SAIDA}>&1 {_GENJUTSU_ERRO}>&2
  exec >$_GENJUTSU_PTS 2>&1
  _genjutsu_paginadores cat
}

# precmd (antes do precmd do Kali): devolve o terminal, avisa o ajudante e solta os corvos com o que o comando escreveu
_genjutsu_depois() {
  (( ${+_GENJUTSU_BASE} )) || return 0
  local base=$_GENJUTSU_BASE i
  unset _GENJUTSU_BASE _GENJUTSU_PTS
  if (( ${+_GENJUTSU_SAIDA} )); then
    exec 1>&$_GENJUTSU_SAIDA 2>&$_GENJUTSU_ERRO {_GENJUTSU_SAIDA}>&- {_GENJUTSU_ERRO}>&-
    unset _GENJUTSU_SAIDA _GENJUTSU_ERRO
    _genjutsu_paginadores
  fi
  : >| $base.fim
  for (( i = 0; i < 300; i++ )); do
    [[ -e $base.saida ]] && break
    _genjutsu_pausa
  done
  [[ -s $base.saida ]] && command genjutsu < $base.saida
  rm -f -- $base.{pty,fim,saida}
}

_genjutsu_pausa() {                                     # 1 centésimo de segundo
  if (( ${+builtins[zselect]} )); then zselect -t 1; else sleep 0.01; fi
  return 0
}

# o precmd do Kali (linha em branco antes do prompt e título da janela) ganha outro nome e roda depois dos corvos
if (( ${+functions[precmd]} && ! ${+functions[_itachi_precmd_kali]} )) &&
   [[ ${functions[precmd]} != *_genjutsu_depois* ]]; then
  functions -c precmd _itachi_precmd_kali 2>/dev/null ||
    eval "_itachi_precmd_kali() { ${functions[precmd]} }"
fi
precmd() {
  _genjutsu_depois
  (( ${+functions[_itachi_precmd_kali]} )) && _itachi_precmd_kali "$@"
}
(( ${preexec_functions[(Ie)_genjutsu_antes]} )) || preexec_functions+=(_genjutsu_antes)
_genjutsu_sair() { [[ -n $_GENJUTSU_TMP ]] && rm -rf -- $_GENJUTSU_TMP }
(( ${zshexit_functions[(Ie)_genjutsu_sair]} )) || zshexit_functions+=(_genjutsu_sair)

# genjutsu: liga e desliga | genjutsu ligar | genjutsu desligar | genjutsu <comando>: só este comando com os corvos
function genjutsu {
  case ${1-} in
    ('')
      if _genjutsu_ligado; then genjutsu desligar; else genjutsu ligar; fi
      return ;;
    (ligar|on)
      rm -f ~/.itachi-genjutsu-desligado
      print 'genjutsu ligado: o resultado de cada comando chega com os corvos  (desligar: genjutsu · uma linha sem: Alt+Enter)'
      return 0 ;;
    (desligar|off)
      : >| ~/.itachi-genjutsu-desligado
      print 'genjutsu desligado  (ligar: genjutsu · uma linha com: Alt+Enter ou genjutsu <comando>)'
      return 0 ;;
  esac
  if (( ${+_GENJUTSU_SAIDA} )); then                    # a linha já está indo para o terminal falso (preexec)
    "$@"
    return
  fi
  if _genjutsu_fora "$*"; then
    print -u2 "genjutsu: $1 é interativo; vai sem os corvos"
    "$@"
    return
  fi
  "$@" 2>&1 | command genjutsu                          # sem o terminal falso: pelo cano (sem as cores do comando)
  return ${pipestatus[1]}
}
alias genjutsu='genjutsu '   # o espaço deixa os apelidos funcionarem depois do genjutsu (genjutsu ll)

# Alt+Enter: esta linha ao contrário (sem os corvos quando o genjutsu está ligado, com eles quando está desligado)
_itachi_genjutsu_enter() {
  typeset -g _GENJUTSU_INVERTE=1
  zle accept-line
}
zle -N _itachi_genjutsu_enter
bindkey '^[^M' _itachi_genjutsu_enter

_itachi_paleta
configure_prompt
_itachi_cores
[[ -e ~/.itachi-sem-arte ]] || _itachi_arte
