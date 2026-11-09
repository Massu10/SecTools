# Troca de tema no terminal do Kali: Itachi ou Máscara verde ("matrix"), na hora, sem reinstalar nada.
# Instalado pelo instalar-itachi.sh (passo prompt) em /usr/local/share/itachi/ (dono root, 0644). O .zshrc do usuário e
# o do root só têm uma linha que lê este arquivo, e ele carrega o tema escolhido: o itachi.zsh ou o mascara.zsh da
# Máscara verde (kali-visual, instalada pelo Windows; sem ela, fica só o Itachi).
# Comandos: tema           alterna entre os dois
#           tema matrix    Máscara verde: prompt, a máscara, a chuva de código, cores do terminal e papel de parede
#                          verdes, e as janelas, os ícones e o painel de antes do Itachi
#           tema itachi    volta ao Itachi (no modo em que estava: Itachi ou Tsukuyomi)
# A escolha fica em ~/.kali-tema (sem ele: Itachi); cada usuário tem a sua, o root também. A aba se reabre sozinha já no
# tema novo; as outras abas abertas mudam quando forem reabertas.
[[ -o interactive ]] || return 0

typeset -g _TEMA_ITACHI=/usr/local/share/itachi/itachi.zsh _TEMA_MASCARA=/usr/local/share/mascara/mascara.zsh
typeset -g _TEMA_XF=${XDG_CONFIG_HOME:-$HOME/.config}/itachi-tema   # onde o instalar-itachi.sh guarda o XFCE de antes

_tema_escolhido() {   # REPLY: o tema salvo (matrix ou itachi), contanto que o arquivo dele esteja instalado
  REPLY=
  [[ -r ~/.kali-tema ]] && REPLY=$(<~/.kali-tema)
  if [[ $REPLY == matrix && -r $_TEMA_MASCARA ]] || [[ ! -r $_TEMA_ITACHI && -r $_TEMA_MASCARA ]]; then
    REPLY=matrix
  else
    REPLY=itachi
  fi
}
_tema_nome() { if [[ $1 == matrix ]]; then REPLY='Máscara verde (matrix)'; else REPLY=Itachi; fi }

# ---------------------------------------------------------------- cores do QTerminal
_tema_esquema() {     # matrix|itachi -> REPLY: o esquema de cores deste usuário nesse tema, no modo em que ele está
  if [[ $1 == matrix ]]; then
    if [[ -e ~/.mascara-cores-originais ]]; then        # o "cores original" da Máscara: o esquema padrão do Kali
      REPLY=$(sed -n 's/^colorScheme=//p' /etc/xdg/qterminal.org/qterminal.ini 2>/dev/null | head -n 1)
      [[ -n $REPLY && $REPLY != Mascara* ]] || REPLY=Kali-Dark
    elif (( EUID == 0 )); then REPLY=MascaraRoot
    else REPLY=Mascara; fi
  elif [[ -e ~/.itachi-tsukuyomi ]]; then REPLY=Tsukuyomi
  elif (( EUID == 0 )); then REPLY=ItachiRoot
  else REPLY=Itachi; fi
}
_tema_qterminal() {   # esquema: grava no qterminal.ini (o QTerminal usa nas abas e janelas novas)
  emulate -L zsh
  local ini=${XDG_CONFIG_HOME:-$HOME/.config}/qterminal.org/qterminal.ini
  local -a arq=(/usr/share/qtermwidget*/color-schemes/$1.colorscheme(N))
  [[ $1 =~ '^[A-Za-z0-9_. -]+$' && -f $ini && -w $ini ]] && (( ${#arq} )) || return 1
  if grep -q '^colorScheme=' $ini; then
    sed -i "s/^colorScheme=.*/colorScheme=$1/" $ini
  else
    grep -q '^\[General\]' $ini || return 1
    sed -i "/^\[General\]/a colorScheme=$1" $ini
  fi
}

# ---------------------------------------------------------------- papel de parede (só o usuário, na sessão do XFCE)
_tema_papel() {       # matrix|itachi
  emulate -L zsh
  (( EUID && ${+commands[xfconf-query]} )) && [[ -n $DISPLAY ]] || return 1
  local arq p feito=1
  if [[ $1 == itachi ]]; then
    arq=/usr/share/backgrounds/itachi/papel-itachi
    [[ -e ~/.itachi-tsukuyomi ]] && arq=/usr/share/backgrounds/itachi/papel-tsukuyomi
    if [[ -r $arq.png ]]; then arq+=.png; else arq+=.svg; fi
  elif [[ -e ~/.mascara-cores-originais ]]; then        # o mesmo desenho nas cores do Kali; sem ele, o padrão do Kali
    arq=/usr/share/backgrounds/mascara/kali-mascara-original.png
    [[ -r $arq ]] || arq=/usr/share/backgrounds/kali-16x9/default
  else
    arq=/usr/share/backgrounds/mascara/kali-mascara-verde.png
  fi
  if [[ ! -r $arq && $1 == matrix && -r $_TEMA_XF/xfconf.tsv ]]; then   # Máscara sem papel: o de antes do Itachi
    arq=$(awk -F'\t' '$2 ~ /\/last-image$/ && $3 == "S" { print $4; exit }' $_TEMA_XF/xfconf.tsv)
  fi
  [[ -n $arq && -r $arq ]] || return 1
  for p in ${(f)"$(xfconf-query -c xfce4-desktop -l 2>/dev/null)"}; do
    [[ $p == */last-image ]] || continue
    xfconf-query -c xfce4-desktop -p $p -s $arq 2>/dev/null && feito=0
  done
  return $feito
}

# ---------------------------------------------------------------- janelas, ícones e painel (só o usuário, no XFCE)
# O Itachi deixou em vermelho o tema das janelas, os ícones e o painel, e o instalar-itachi.sh guardou em xfconf.tsv os
# valores de antes (canal, propriedade, S texto | A lista de números | N não havia, valor). O "tema matrix" volta a
# esses valores e guarda os do Itachi em xfconf-itachi.tsv, que só existe enquanto a área de trabalho está no matrix;
# o "tema itachi" devolve os guardados e apaga o arquivo. O papel de parede fica de fora (cada tema tem o seu, acima).
_tema_xf_le() {       # canal propriedade -> REPLY: "S<tab>valor", "A<tab>números" ou "N<tab>" (não existe)
  local v; local -a l
  if v=$(LC_ALL=C.UTF-8 xfconf-query -c $1 -p $2 2>/dev/null); then
    if [[ $v == 'Value is an array'* ]]; then
      l=("${(@f)v}"); REPLY="A"$'\t'"${(j: :)l[3,-1]}"
    else
      REPLY="S"$'\t'"$v"
    fi
  else
    REPLY="N"$'\t'
  fi
}
_tema_xf_poe() {      # canal propriedade S|A|N valor
  local tipo=string x; local -a a
  case $3 in
    S)
      if xfconf-query -c $1 -p $2 >/dev/null 2>&1; then
        LC_ALL=C.UTF-8 xfconf-query -c $1 -p $2 -s "$4"
      else                                              # não existe mais: cria, com o tipo que o valor tem cara de ter
        [[ $4 == <-> ]] && tipo=int
        [[ $4 == (true|false) ]] && tipo=bool
        LC_ALL=C.UTF-8 xfconf-query -c $1 -p $2 -n -t $tipo -s "$4"
      fi ;;
    A)
      for x in ${=4}; do a+=(-t double -s $x); done
      (( ${#a} )) && LC_ALL=C.UTF-8 xfconf-query -c $1 -p $2 -n $a ;;
    *)
      xfconf-query -c $1 -p $2 -r 2>/dev/null
      return 0 ;;
  esac
}
_tema_mesa() {        # matrix|itachi. Volta 1 quando não dá para mexer (root, fora do XFCE, instalador sem os valores)
  emulate -L zsh
  local antes=$_TEMA_XF/xfconf.tsv guardado=$_TEMA_XF/xfconf-itachi.tsv canal prop modo val painel=0 REPLY
  (( EUID && ${+commands[xfconf-query]} )) && [[ -n $DISPLAY && -s $antes ]] || return 1
  xfconf-query -c xsettings -l >/dev/null 2>&1 || return 1
  if [[ $1 == matrix ]]; then
    [[ -e $guardado ]] && return 0                      # já está com os de antes
    : >| $guardado.novo || return 1
    while IFS=$'\t' read -r canal prop modo val; do
      [[ -n $canal && $prop != */last-image ]] || continue
      _tema_xf_le $canal $prop
      print -r -- "$canal"$'\t'"$prop"$'\t'"$REPLY" >> $guardado.novo
      _tema_xf_poe $canal $prop $modo "$val" 2>/dev/null
      [[ $canal == xfce4-panel ]] && painel=1
    done < $antes
    mv -f $guardado.novo $guardado
  else
    [[ -e $guardado ]] || return 0                      # já está com os do Itachi
    while IFS=$'\t' read -r canal prop modo val; do
      [[ -n $canal ]] || continue
      _tema_xf_poe $canal $prop $modo "$val" 2>/dev/null
      [[ $canal == xfce4-panel ]] && painel=1
    done < $guardado
    rm -f $guardado
  fi
  (( painel && ${+commands[xfce4-panel]} )) && xfce4-panel -r >/dev/null 2>&1   # o painel relê as cores (pisca)
  return 0
}

# ---------------------------------------------------------------- reabrir a aba no tema novo
# O QTerminal não troca as cores de uma aba aberta e um shell não descarrega um tema: abre uma aba nova na mesma pasta
# (pelo D-Bus dele), que já nasce com as cores e o tema novos, e fecha esta. Só quando nada roda nesta aba e o shell é
# o da própria aba.
_tema_reabrir_aba() {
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

# ---------------------------------------------------------------- o comando
tema() {
  emulate -L zsh
  local quer nome esquema REPLY mesa=0 papel=0 cores=0
  case ${1:-} in
    '')                           if [[ $_TEMA_CARREGADO == matrix ]]; then quer=itachi; else quer=matrix; fi ;;
    matrix|mascara|máscara|verde) quer=matrix ;;
    itachi)                       quer=itachi ;;
    *)
      print -u2 'uso: tema (alterna) | tema matrix (Máscara verde) | tema itachi'
      return 2 ;;
  esac
  if [[ $quer == matrix && ! -r $_TEMA_MASCARA ]]; then
    print -u2 "tema: a Máscara verde não está instalada neste Kali (falta $_TEMA_MASCARA)"
    print -u2 '      instale pelo Windows (seguranca\kali-visual\instalar-tema.ps1) e depois rode no Kali, na pasta'
    print -u2 '      do tema Itachi: bash instalar-itachi.sh prompt'
    return 1
  fi
  if [[ $quer == itachi && ! -r $_TEMA_ITACHI ]]; then
    print -u2 "tema: o Itachi não está instalado neste Kali (falta $_TEMA_ITACHI)"
    return 1
  fi
  if [[ $quer == matrix ]]; then print matrix >| ~/.kali-tema || return 1; else rm -f ~/.kali-tema; fi
  _tema_mesa $quer && mesa=1
  _tema_papel $quer && papel=1
  _tema_esquema $quer; esquema=$REPLY
  _tema_qterminal $esquema && cores=1
  _tema_nome $quer; nome=$REPLY
  if [[ $quer == $_TEMA_CARREGADO ]]; then
    if [[ $quer == matrix ]]; then REPLY=itachi; else REPLY=matrix; fi
    print -r -- "◉ já está no tema $nome (trocar: tema $REPLY)"
    return 0
  fi
  (( cores )) && _tema_reabrir_aba                      # não volta daqui se der certo: a aba nova assume
  # não deu para reabrir a aba (algo rodando nela? não é o QTerminal?): recarrega o shell nesta mesma aba
  print -r -- "◉ tema $nome"
  if (( cores )); then
    print -r -- "  cores do terminal ($esquema): nas abas novas (Ctrl+Shift+T)"
  else
    print -r -- "  não achei o qterminal.ini ou o esquema $esquema: as cores do terminal ficaram como estavam"
  fi
  (( EUID == 0 )) || [[ -n $DISPLAY ]] || print -r -- "  fora da sessão gráfica: papel de parede, janelas e painel ficaram como estavam"
  if (( ${#jobstates} == 0 )) && [[ -t 0 && -t 1 ]]; then
    print -r -- "  recarregando este terminal"
    unset MASCARA_JA_MOSTRADA GROFF_NO_SGR              # o tema novo mostra a arte dele e põe as cores do man
    exec zsh
  fi
  if (( ${#jobstates} )); then
    print -r -- "  há programas rodando nesta aba (jobs): o tema novo vem numa aba nova (Ctrl+Shift+T)"
  else
    print -r -- "  o tema novo vem no próximo terminal que abrir"
  fi
}

# ---------------------------------------------------------------- carrega o tema escolhido
# (fora de função: os temas definem variáveis e atalhos globais)
_tema_escolhido
typeset -g _TEMA_CARREGADO=$REPLY
if [[ $_TEMA_CARREGADO == matrix ]]; then
  source $_TEMA_MASCARA
  (( ${+_CHUVA_FORA} )) && _CHUVA_FORA+=(tema)          # a chuva não pega o tema: ele reabre a aba ou recarrega o shell
elif [[ -r $_TEMA_ITACHI ]]; then
  source $_TEMA_ITACHI
fi
