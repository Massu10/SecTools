#!/bin/bash
# Roda no Linux do WSL (root) com o disco do Kali conectado: copia a pasta do tema Itachi para ~/kali-itachi do
# usuário do Kali (só copia; quem aplica o tema é o instalar-itachi.sh, rodado lá dentro).
# Pelo Windows: .\enviar-para-kali.ps1 (chama o ..\kali-acesso\aplicar-no-kali.ps1, que desliga e monta o disco).
# Uso: bash enviar-para-kali.sh <pasta do tema>          Outro usuário: USUARIO_KALI=nome bash enviar-para-kali.sh ...
set -u
PAY=${1:?informe a pasta do tema}
U=${USUARIO_KALI:-kali}
M=/mnt/kali-disco
[ -f "$PAY/instalar-itachi.sh" ] || { echo "ERRO: $PAY não é a pasta do tema (falta instalar-itachi.sh)"; exit 1; }

mkdir -p "$M"
ACHOU=""
for dev in $(lsblk -lnpo NAME,TYPE | awk '$2=="part"{print $1}'); do
  findmnt -rn -S "$dev" >/dev/null 2>&1 && continue
  mount -o ro "$dev" "$M" 2>/dev/null || continue
  if grep -q '^ID=kali' "$M/etc/os-release" 2>/dev/null; then ACHOU="$dev"; umount "$M"; break; fi
  umount "$M"
done
[ -z "$ACHOU" ] && { echo "ERRO: não achei a partição do Kali"; exit 2; }
mount "$ACHOU" "$M" || exit 3
trap 'sync; umount "$M" && echo "disco do Kali fechado"' EXIT
echo "Kali em $ACHOU: $(grep '^PRETTY_NAME=' "$M/etc/os-release" | cut -d= -f2)"

KU=$(awk -F: -v u="$U" '$1==u{print $3":"$4}' "$M/etc/passwd")
CASA=$(awk -F: -v u="$U" '$1==u{print $6}' "$M/etc/passwd")
[ -n "$KU" ] && [ -n "$CASA" ] || { echo "ERRO: o usuário '$U' não existe no Kali (use USUARIO_KALI=nome)"; exit 4; }

DEST="$M$CASA/kali-itachi"
rm -rf "$DEST.novo" && mkdir -p "$DEST.novo" || exit 5
for f in "$PAY"/*; do
  case $(basename "$f") in *.ps1) continue ;; esac           # o que só serve no Windows fica de fora
  cp -r "$f" "$DEST.novo/"
done
# fim de linha do Linux (por garantia, se o git do Windows tiver trocado)
sed -i 's/\r$//' "$DEST.novo"/*.sh "$DEST.novo"/*.zsh "$DEST.novo"/*.py "$DEST.novo"/*.colorscheme "$DEST.novo"/*.md \
  "$DEST.novo"/corvos "$DEST.novo"/genjutsu
rm -rf "$DEST" && mv "$DEST.novo" "$DEST" || exit 5
chown -R "$KU" "$DEST"
chmod 755 "$DEST" "$DEST"/*.sh "$DEST"/corvos "$DEST"/genjutsu
echo "copiado para $CASA/kali-itachi ($(ls "$DEST" | wc -l) arquivos):"
ls "$DEST" | sed 's/^/  /'
echo "no Kali: cd ~/kali-itachi && bash instalar-itachi.sh tudo   (ou um passo de cada vez, veja o README.md)"
